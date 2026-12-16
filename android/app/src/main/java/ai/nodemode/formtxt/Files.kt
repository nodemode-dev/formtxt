package ai.nodemode.formtxt

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream

object Files {
    private const val NAME_MAX = 120
    private val unsafe = Regex("[^A-Za-z0-9 ._()-]")
    val OPENS = setOf("ftxt", "docx", "doc", "odt", "rtf", "txt", "md", "markdown", "html", "htm")
    private val BY_TYPE = mapOf(
        "application/x-formtxt" to "ftxt",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document" to "docx",
        "application/msword" to "doc",
        "application/vnd.oasis.opendocument.text" to "odt",
        "application/rtf" to "rtf",
        "text/rtf" to "rtf",
        "text/markdown" to "md",
        "text/x-markdown" to "md",
        "text/html" to "html",
        "text/plain" to "txt",
    )

    fun home(context: Context): File = File(context.filesDir, "FormTxt").canonicalFile

    fun exports(context: Context): File = File(home(context), "Exports").apply { mkdirs() }

    fun inside(context: Context, path: String): File? {
        val file = runCatching { File(path).canonicalFile }.getOrNull() ?: return null
        val root = home(context)
        return file.takeIf { it.isFile && it.path.startsWith(root.path + File.separator) }
    }

    fun displayName(context: Context, uri: Uri): String? = runCatching {
        context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { cursor ->
            if (cursor.moveToFirst()) cursor.getString(0) else null
        }
    }.getOrNull() ?: uri.lastPathSegment?.substringAfterLast('/')

    private fun place(context: Context, given: String, type: String?): File {
        val clean = unsafe.replace(given, "_").trim('.', ' ').take(NAME_MAX).ifEmpty { "Document" }
        val ext = clean.substringAfterLast('.', "").lowercase()
        val name = if (ext in OPENS) clean else "$clean.${BY_TYPE[type?.substringBefore(';')?.trim()] ?: "txt"}"
        val inbox = File(home(context), "Inbox").apply { mkdirs() }
        val stem = name.substringBeforeLast('.')
        val tail = name.substringAfterLast('.')
        var target = File(inbox, name)
        var n = 2
        while (target.exists()) target = File(inbox, "$stem ($n).$tail").also { n++ }
        return target
    }

    fun bringIn(context: Context, uri: Uri, type: String?): File? = runCatching {
        val target = place(context, displayName(context, uri).orEmpty(), type ?: context.contentResolver.getType(uri))
        context.contentResolver.openInputStream(uri)?.use { input -> FileOutputStream(target).use { input.copyTo(it) } }
            ?: return null
        target
    }.getOrNull()

    fun bringInText(context: Context, title: String?, text: String): File? = runCatching {
        val target = place(context, (title?.takeIf { it.isNotBlank() } ?: "Shared text") + ".txt", "text/plain")
        target.writeText(text)
        target
    }.getOrNull()

    fun copyOut(context: Context, file: File, uri: Uri): Boolean = runCatching {
        context.contentResolver.openOutputStream(uri, "wt")?.use { out -> FileInputStream(file).use { it.copyTo(out) } } != null
    }.getOrDefault(false)

    fun export(context: Context, name: String, bytes: ByteArray): File {
        val clean = unsafe.replace(name, "_").trim('.', ' ').take(NAME_MAX).ifEmpty { "Document" }
        return File(exports(context), clean).apply { writeBytes(bytes) }
    }
}
