-- ============================================
-- 01_init.sql —— 创建数据库 + 启用扩展
-- 执行方式：
--   psql -U postgres -f 01_init.sql
-- ============================================

-- 创建数据库（如果不存在）
-- 注意：CREATE DATABASE 不能在事务块中执行，单独跑
-- psql -U postgres -c "CREATE DATABASE surgery_agent;"

-- 以下在 surgery_agent 数据库中执行
-- psql -U postgres -d surgery_agent -f 01_init.sql

-- 启用 pgvector 扩展（向量检索）
CREATE EXTENSION IF NOT EXISTS vector;

-- 检查扩展
SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';
