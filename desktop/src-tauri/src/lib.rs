mod backend;
mod commands;
mod keychain;
mod permissions;

use backend::BackendProcessState;
use permissions::AllowlistState;
use tauri::{Manager, RunEvent};

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let app = tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_fs::init())
        .plugin(tauri_plugin_opener::init())
        .manage(AllowlistState::default())
        .manage(BackendProcessState::default())
        .setup(|app| {
            let backend_state = app.state::<BackendProcessState>();
            let _ = backend_state.ensure_started();
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            commands::pick_authorized_folder,
            commands::list_authorized_folders,
            commands::revoke_authorized_folder,
            commands::list_folder_entries,
            commands::open_authorized_file,
            commands::store_secret,
            commands::has_secret,
            commands::delete_secret,
            backend::get_backend_status,
            backend::restart_backend,
        ])
        .build(tauri::generate_context!())
        .expect("error while building EPINO AI desktop shell");

    app.run(|app_handle, event| {
        if let RunEvent::Exit = event {
            let backend_state = app_handle.state::<BackendProcessState>();
            backend_state.stop();
        }
    });
}
