-- 平台库初始化（M1：仅保障库与字符集；W2 起由 SQLAlchemy 建表）
CREATE DATABASE IF NOT EXISTS replayguard
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;
