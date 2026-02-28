-- Schema SQL para ZenCash AI
-- Copia y pega este código en tu cliente MySQL para crear la base de datos

-- Crear base de datos
CREATE DATABASE IF NOT EXISTS zencash_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE zencash_ai;

-- Crear tabla de transacciones
CREATE TABLE IF NOT EXISTS transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    type ENUM('income', 'expense') NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_date (date),
    INDEX idx_type (type),
    INDEX idx_category (category)
);

-- Crear tabla de configuración de usuario (para futuras expansiones)
CREATE TABLE IF NOT EXISTS user_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    setting_key VARCHAR(100) NOT NULL UNIQUE,
    setting_value TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Crear tabla de sesiones de música (para integración con Spotify)
CREATE TABLE IF NOT EXISTS music_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_date DATE NOT NULL,
    playlist_type VARCHAR(50) NOT NULL, -- 'focus', 'lofi', 'productivity'
    playlist_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_session_date (session_date)
);

-- Insertar configuración por defecto
INSERT INTO user_settings (setting_key, setting_value) VALUES 
('default_currency', 'USD'),
('focus_music_enabled', 'true'),
('news_enabled', 'true'),
('monthly_budget', '2000.00')
ON DUPLICATE KEY UPDATE setting_value = VALUES(setting_value);

-- Crear vista para balance mensual
CREATE VIEW monthly_balance AS
SELECT 
    DATE_FORMAT(date, '%Y-%m') as month,
    SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END) as total_income,
    SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END) as total_expenses,
    SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END) - 
    SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END) as balance
FROM transactions 
GROUP BY DATE_FORMAT(date, '%Y-%m')
ORDER BY month DESC;

-- Crear vista para categorías de gastos
CREATE VIEW expense_categories_summary AS
SELECT 
    category,
    SUM(amount) as total_spent,
    COUNT(*) as transaction_count,
    AVG(amount) as average_amount
FROM transactions 
WHERE type = 'expense'
GROUP BY category
ORDER BY total_spent DESC;
