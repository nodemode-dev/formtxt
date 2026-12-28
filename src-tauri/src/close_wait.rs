use std::sync::Mutex;
use std::time::{Duration, Instant};

use tauri::{Manager, WindowEvent};

const ASK: &str = "window.dispatchEvent(new Event('formtxt-close'))";
const SILENCE: Duration = Duration::from_secs(3);
const PATIENCE: Duration = Duration::from_secs(5);

#[derive(Default)]
struct Held {
    ready: bool,
    refused: bool,
    heard: bool,
    asked: Option<Instant>,
}

#[derive(Default)]
pub struct Close(Mutex<Held>);

#[tauri::command]
pub fn close_answer(window: tauri::WebviewWindow, state: tauri::State<'_, Close>, word: String) {
    if window.label() != "main" {
        return;
    }
    let Ok(mut held) = state.0.lock() else { return };
    match word.as_str() {
        "ready" => {
            held.ready = true;
            held.refused = false;
        }
        "wait" => held.heard = true,
        "stay" => {
            held.refused = true;
            held.asked = None;
        }
        "go" if held.asked.is_some() => {
            drop(held);
            let _ = window.destroy();
        }
        _ => {}
    }
}

pub fn track(window: &tauri::Window, event: &WindowEvent) {
    let WindowEvent::CloseRequested { api, .. } = event else { return };
    if window.label() != "main" {
        return;
    }
    let state = window.state::<Close>();
    let Ok(mut held) = state.0.lock() else { return };
    if !held.ready || held.refused || held.asked.is_some_and(|at| at.elapsed() > PATIENCE) {
        return;
    }
    api.prevent_close();
    if held.asked.is_some() {
        return;
    }
    let asked = Instant::now();
    held.asked = Some(asked);
    held.heard = false;
    drop(held);
    let Some(main) = window.app_handle().get_webview_window("main") else { return };
    let _ = main.eval(ASK);
    std::thread::spawn(move || {
        std::thread::sleep(SILENCE);
        let silent = main.state::<Close>().0.lock().is_ok_and(|held| held.asked == Some(asked) && !held.heard);
        if silent {
            let _ = main.destroy();
        }
    });
}
