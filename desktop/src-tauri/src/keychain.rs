use keyring::Entry;

const SERVICE_NAME: &str = "ai.epino.desktop";

pub fn set_keychain_secret(key: &str, value: &str) -> Result<(), String> {
    let entry = Entry::new(SERVICE_NAME, key).map_err(|e| format!("Keychain error: {e}"))?;
    entry
        .set_password(value)
        .map_err(|e| format!("Failed to store credential in OS keychain: {e}"))
}

pub fn has_keychain_secret(key: &str) -> Result<bool, String> {
    let entry = Entry::new(SERVICE_NAME, key).map_err(|e| format!("Keychain error: {e}"))?;
    match entry.get_password() {
        Ok(_) => Ok(true),
        Err(keyring::Error::NoEntry) => Ok(false),
        Err(e) => Err(format!("Failed to check OS keychain: {e}")),
    }
}

pub fn delete_keychain_secret(key: &str) -> Result<(), String> {
    let entry = Entry::new(SERVICE_NAME, key).map_err(|e| format!("Keychain error: {e}"))?;
    match entry.delete_credential() {
        Ok(()) | Err(keyring::Error::NoEntry) => Ok(()),
        Err(e) => Err(format!("Failed to remove credential from OS keychain: {e}")),
    }
}
