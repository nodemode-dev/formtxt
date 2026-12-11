import pytest

from app.services import agent_lookup, agent_programs, claude_code

CMD = {"COMSPEC": "cmd.exe", "PATH": ""}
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
PNPM_SHIM = ('@SETLOCAL\r\n@IF NOT DEFINED NODE_PATH (\r\n  @SET "NODE_PATH=C:\\pnpm\\global\\5\\node_modules"\r\n) ELSE (\r\n'
             '  @SET "NODE_PATH=%NODE_PATH%;C:\\pnpm\\global\\5\\node_modules"\r\n)\r\n@IF EXIST "%~dp0\\node.exe" (\r\n'
             '  "%~dp0\\node.exe"  "%~dp0\\node_modules\\tool\\cli.js" %*\r\n) ELSE (\r\n'
             '  @SET PATHEXT=%PATHEXT:;.JS;=;%\r\n  node  "%~dp0\\node_modules\\tool\\cli.js" %*\r\n)\r\n')
BUN_SHIM = '@"%~dp0\\bun.exe" "%~dp0\\node_modules\\tool\\cli.js" %*\r\n'
PLAIN = "@echo off\r\n"


def _shim(folder, body=NPM_SHIM, script="node_modules/tool/cli.js", name="tool.cmd"):
    folder.mkdir(parents=True, exist_ok=True)
    shim = folder / name
    shim.write_text(body, encoding="utf-8")
    if script:
        target = folder / script
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("", encoding="utf-8")
    return shim


def test_the_engine_starts_programs_through_the_shared_finder_only():
    assert claude_code.agent_lookup is agent_lookup
    assert agent_programs.agent_lookup is agent_lookup
    assert not hasattr(claude_code, "program_start")
    assert not hasattr(agent_programs, "program_start")


@pytest.mark.parametrize("name", ["tool.cmd", "tool.CMD", "tool.Bat", "tool.cmd.", "tool.cmd "])
def test_an_npm_shim_runs_its_script_with_node_and_no_command_interpreter(tmp_path, name):
    shim = _shim(tmp_path, name=name)
    (tmp_path / "node.exe").write_text("", encoding="utf-8")
    argv = agent_lookup.start_argv([str(shim), "--", 'say "hi" & more\nlines'], CMD, "win32")
    assert argv == [str(tmp_path / "node.exe"), str(tmp_path / "node_modules" / "tool" / "cli.js"), "--", 'say "hi" & more\nlines']


def test_a_pnpm_shim_runs_its_script_with_node(tmp_path):
    shim = _shim(tmp_path, PNPM_SHIM)
    (tmp_path / "node.exe").write_text("", encoding="utf-8")
    argv = agent_lookup.start_argv([str(shim), "--version"], CMD, "win32")
    assert argv == [str(tmp_path / "node.exe"), str(tmp_path / "node_modules" / "tool" / "cli.js"), "--version"]


def test_a_bun_shim_runs_its_script_with_its_own_bun(tmp_path):
    shim = _shim(tmp_path, BUN_SHIM)
    (tmp_path / "bun.exe").write_text("", encoding="utf-8")
    argv = agent_lookup.start_argv([str(shim), "a & b"], CMD, "win32")
    assert argv == [str(tmp_path / "bun.exe"), str(tmp_path / "node_modules" / "tool" / "cli.js"), "a & b"]


def test_a_shim_that_names_an_exe_runs_the_exe_directly(tmp_path):
    shim = _shim(tmp_path, '@"%~dp0\\bin\\tool.exe" %*\r\n', "bin/tool.exe")
    argv = agent_lookup.start_argv([str(shim), "--version"], CMD, "win32")
    assert argv == [str(tmp_path / "bin" / "tool.exe"), "--version"]


def test_a_shim_that_sets_its_own_variable_is_left_to_the_command_interpreter(tmp_path):
    shim = _shim(tmp_path, '@SET "EXTRA=1"\r\n' + BUN_SHIM)
    (tmp_path / "bun.exe").write_text("", encoding="utf-8")
    assert agent_lookup.start_argv([str(shim), "--version"], CMD, "win32") == ["cmd.exe", "/c", str(shim), "--version"]


@pytest.mark.parametrize("word", ["two\nlines", "tab\x07bell", "100%", "%PATH%", 'a"b', "a&b", "a|b", "x>y", "x<y", "a^b", "(x)", "hi!",
                                  "a & b", "say hi!", "50 %", 'say "hi"', "line\r end"])
def test_a_start_left_to_the_command_interpreter_refuses_words_it_would_read_as_its_own(tmp_path, word):
    shim = _shim(tmp_path, PLAIN, None)
    with pytest.raises(agent_lookup.CommandLineRefused, match="standard input or a file"):
        agent_lookup.start_argv([str(shim), "--version", word], CMD, "win32")


def test_a_start_left_to_the_command_interpreter_takes_plain_and_spaced_words(tmp_path):
    shim = _shim(tmp_path, PLAIN, None)
    argv = agent_lookup.start_argv([str(shim), "--version", "two plain words", "C:/a/b.txt", ""], CMD, "win32")
    assert argv == ["cmd.exe", "/c", str(shim), "--version", "two plain words", "C:/a/b.txt", ""]


@pytest.mark.parametrize("name", ["a&b", "50%", "hi!", "a^b", "tools(x86)"])
def test_a_start_left_to_the_command_interpreter_refuses_a_path_it_would_read_as_its_own(tmp_path, name):
    shim = _shim(tmp_path / name, PLAIN, None)
    with pytest.raises(agent_lookup.CommandLineRefused, match="path of this program"):
        agent_lookup.start_argv([str(shim), "--version"], CMD, "win32")


@pytest.mark.parametrize("word", ["two words", ""])
def test_a_program_in_a_folder_with_a_space_refuses_a_word_the_interpreter_would_unquote(tmp_path, word):
    shim = _shim(tmp_path / "with space", PLAIN, None)
    short = agent_lookup.short_name(str(shim))
    if short == str(shim):
        with pytest.raises(agent_lookup.CommandLineRefused):
            agent_lookup.start_argv([str(shim), "--version", word], CMD, "win32")
    else:
        assert agent_lookup.start_argv([str(shim), "--version", word], CMD, "win32") == ["cmd.exe", "/c", short, "--version", word]


def test_a_program_in_a_folder_with_a_space_takes_plain_words(tmp_path):
    shim = _shim(tmp_path / "with space", PLAIN, None)
    argv = agent_lookup.start_argv([str(shim), "--version", "-p"], CMD, "win32")
    assert argv == ["cmd.exe", "/c", str(shim), "--version", "-p"]


def test_a_refused_start_is_an_os_error_the_routes_already_answer():
    assert issubclass(agent_lookup.CommandLineRefused, OSError)


def test_an_exe_on_windows_starts_directly_with_its_words(tmp_path):
    assert agent_lookup.start_argv(["C:/tools/claude.exe", "a & b"], CMD, "win32") == ["C:/tools/claude.exe", "a & b"]


def test_off_windows_the_start_goes_through_the_login_shell(tmp_path):
    argv = agent_lookup.start_argv(["/bin/tool", "a&b"], {"SHELL": "/bin/sh"}, "linux")
    assert argv == ["/bin/sh", "-l", "-c", "exec /bin/tool 'a&b'"]
