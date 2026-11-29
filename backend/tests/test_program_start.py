import pytest

from app.services import program_start

NPM_SHIM = """@ECHO off
GOTO start
:find_dp0
SET dp0=%~dp0
EXIT /b
:start
SETLOCAL
CALL :find_dp0

IF EXIST "%dp0%\\node.exe" (
  SET "_prog=%dp0%\\node.exe"
) ELSE (
  SET "_prog=node"
  SET PATHEXT=%PATHEXT:;.JS;=;%
)

endLocal & goto #_undefined_# 2>NUL || title %COMSPEC% & "%_prog%"  "%dp0%\\node_modules\\tool\\cli.js" %*
"""


def _shim(tmp_path, body=NPM_SHIM, script="node_modules/tool/cli.js"):
    shim = tmp_path / "tool.cmd"
    shim.write_text(body, encoding="utf-8")
    if script:
        target = tmp_path / script
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("", encoding="utf-8")
    return shim


def test_an_npm_shim_on_windows_runs_its_script_with_node_and_no_command_interpreter(tmp_path):
    shim = _shim(tmp_path)
    (tmp_path / "node.exe").write_text("", encoding="utf-8")
    argv = program_start.start_argv([str(shim), "--", 'say "hi" & more\nlines'], {"PATH": ""}, "win32")
    assert argv == [str(tmp_path / "node.exe"), str((tmp_path / "node_modules" / "tool" / "cli.js").resolve()), "--", 'say "hi" & more\nlines']


def test_a_shim_that_names_an_exe_runs_the_exe_directly(tmp_path):
    shim = _shim(tmp_path, '@"%~dp0\\bin\\tool.exe" %*\r\n', "bin/tool.exe")
    argv = program_start.start_argv([str(shim), "--version"], {"PATH": ""}, "win32")
    assert argv == [str((tmp_path / "bin" / "tool.exe").resolve()), "--version"]


@pytest.mark.parametrize("word", ["two\nlines", "tab\x07bell", "100%", "%PATH%", 'a"b', "a&b", "a|b", "x>y", "x<y", "a^b", "(x)", "hi!"])
def test_a_shim_left_to_the_command_interpreter_refuses_words_it_would_read_as_its_own(tmp_path, word):
    shim = _shim(tmp_path, "@echo off\r\n", None)
    with pytest.raises(program_start.UnsafeArgument):
        program_start.start_argv([str(shim), word], {"PATH": ""}, "win32")


@pytest.mark.parametrize("word", ["a & b", "two (words)", "say hi!", "x | y", "a > b", "a < b", "a ^ b", "50 %", 'say "hi"', "two words\x7f", "line\r end"])
def test_a_shim_left_to_the_command_interpreter_refuses_those_words_with_a_space_too(tmp_path, word):
    shim = _shim(tmp_path, "@echo off\r\n", None)
    with pytest.raises(program_start.UnsafeArgument, match="standard input or a file"):
        program_start.start_argv([str(shim), "--version", word], {"PATH": ""}, "win32")


def test_a_shim_left_to_the_command_interpreter_takes_plain_and_spaced_words(tmp_path):
    shim = _shim(tmp_path, "@echo off\r\n", None)
    argv = program_start.start_argv([str(shim), "--version", "two plain words", "C:/a/b.txt", ""], {"COMSPEC": "cmd.exe", "PATH": ""}, "win32")
    assert argv == ["cmd.exe", "/c", str(shim), "--version", "two plain words", "C:/a/b.txt", ""]


@pytest.mark.parametrize("name", ["a&b", "50%", "hi!", "a^b"])
def test_a_shim_left_to_the_command_interpreter_refuses_a_path_it_would_read_as_its_own(tmp_path, name):
    folder = tmp_path / name
    folder.mkdir()
    shim = _shim(folder, "@echo off\r\n", None)
    with pytest.raises(program_start.UnsafeArgument):
        program_start.start_argv([str(shim), "--version"], {"PATH": ""}, "win32")


def test_a_shim_in_a_folder_with_brackets_left_to_the_command_interpreter_starts(tmp_path):
    folder = tmp_path / "tools(x86)"
    folder.mkdir()
    shim = _shim(folder, "@echo off\r\n", None)
    argv = program_start.start_argv([str(shim), "--version"], {"COMSPEC": "cmd.exe", "PATH": ""}, "win32")
    assert argv == ["cmd.exe", "/c", str(shim), "--version"]


def test_an_npm_shim_keeps_words_the_command_interpreter_would_refuse(tmp_path):
    shim = _shim(tmp_path)
    (tmp_path / "node.exe").write_text("", encoding="utf-8")
    argv = program_start.start_argv([str(shim), "a & b (c) ^ ! 100% \"q\" | < >"], {"PATH": ""}, "win32")
    assert argv[-1] == "a & b (c) ^ ! 100% \"q\" | < >"
    assert "cmd.exe" not in argv


def test_an_unsafe_start_is_an_os_error_the_routes_already_answer():
    assert issubclass(program_start.UnsafeArgument, OSError)


def test_off_windows_the_start_is_the_finders_own(tmp_path):
    argv = program_start.start_argv(["/bin/tool", "a&b"], {"SHELL": "/bin/sh"}, "linux")
    assert argv == ["/bin/sh", "-l", "-c", "exec /bin/tool 'a&b'"]


@pytest.mark.parametrize("word", ["a & b", "two words", ""])
def test_a_shim_in_a_folder_with_a_space_left_to_the_command_interpreter_refuses_a_word_it_would_quote(tmp_path, word):
    folder = tmp_path / "with space"
    folder.mkdir()
    shim = _shim(folder, "@echo off\r\n", None)
    with pytest.raises(program_start.UnsafeArgument):
        program_start.start_argv([str(shim), "--version", word], {"PATH": ""}, "win32")


def test_a_shim_in_a_folder_with_a_space_left_to_the_command_interpreter_takes_plain_words(tmp_path):
    folder = tmp_path / "with space"
    folder.mkdir()
    shim = _shim(folder, "@echo off\r\n", None)
    argv = program_start.start_argv([str(shim), "--version", "-p"], {"COMSPEC": "cmd.exe", "PATH": ""}, "win32")
    assert argv == ["cmd.exe", "/c", str(shim), "--version", "-p"]
