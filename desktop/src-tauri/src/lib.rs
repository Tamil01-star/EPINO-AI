mod commands;
mod keychain;
mod permissions;

use permissions::AllowlistState;

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_fs::init())
        .plugin(tauri_plugin_opener::init())
        .manage(AllowlistState::default())
        .invoke_handler(tauri::generate_handler![
            commands::pick_authorized_folder,
            commands::list_authorized_folders,
            commands::revoke_authorized_folder,
            commands::list_folder_entries,
            commands::open_authorized_file,
            commands::store_secret,
            commands::has_secret,
            commands::delete_secret,
        ])
        .run(tauri::generate_context!())
        .expect("error while running EPINO AI desktop shell");
}
