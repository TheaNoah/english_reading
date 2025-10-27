-- MySQL数据库创建脚本
-- 请使用root用户执行

-- 创建数据库
CREATE DATABASE IF NOT EXISTS english_reading_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 创建用户并授予权限
CREATE USER IF NOT EXISTS 'english_db_user'@'localhost' IDENTIFIED BY 'english_123';
GRANT ALL PRIVILEGES ON english_reading_db.* TO 'english_db_user'@'localhost';
FLUSH PRIVILEGES;

-- 查看数据库
SHOW DATABASES;
