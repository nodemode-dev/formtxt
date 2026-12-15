package ai.nodemode.formtxt

import android.app.Application

class FormtxtApp : Application() {
    val engine: Engine by lazy { Engine(this) }
}
