-- ============================================
-- 02_schema.sql —— 创建所有表
-- 执行方式：
--   psql -U postgres -d surgery_agent -f 02_schema.sql
-- ============================================

-- 清理旧表（按依赖顺序删除）
DROP TABLE IF EXISTS feedback        CASCADE;
DROP TABLE IF EXISTS queries         CASCADE;
DROP TABLE IF EXISTS segmentation_results CASCADE;
DROP TABLE IF EXISTS reviews         CASCADE;
DROP TABLE IF EXISTS video_fragments CASCADE;
DROP TABLE IF EXISTS video_sources   CASCADE;
DROP TABLE IF EXISTS procedure_steps CASCADE;
DROP TABLE IF EXISTS procedures      CASCADE;
DROP TABLE IF EXISTS users           CASCADE;

-- ============================================
-- 1. 用户表
-- ============================================
CREATE TABLE users (
    id          SERIAL PRIMARY KEY,
    username    VARCHAR(50)  NOT NULL UNIQUE,
    role        VARCHAR(20)  NOT NULL DEFAULT 'student' CHECK (role IN ('admin', 'student')),
    display_name VARCHAR(100),
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ  NOT NULL DEFAULT now()
);

COMMENT ON TABLE users IS '用户';
COMMENT ON COLUMN users.role IS 'admin=管理员, student=医学生/住院医';

-- ============================================
-- 2. 术式定义
-- ============================================
CREATE TABLE procedures (
    id                     SERIAL PRIMARY KEY,
    code                   VARCHAR(20)  NOT NULL UNIQUE,
    name                   VARCHAR(100) NOT NULL,
    name_en                VARCHAR(100),
    approach               VARCHAR(50),
    department             VARCHAR(50),
    complications          JSONB,
    contraindications      JSONB,
    preoperative_assessment JSONB,
    created_at             TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at             TIMESTAMPTZ  NOT NULL DEFAULT now()
);

COMMENT ON TABLE procedures IS '术式定义（如：腹腔镜胆囊切除术）';
COMMENT ON COLUMN procedures.code IS '术式编码，如 LC-001';

-- ============================================
-- 3. 术式步骤（树形结构）
-- ============================================
CREATE TABLE procedure_steps (
    id                       SERIAL PRIMARY KEY,
    procedure_id             INTEGER      NOT NULL REFERENCES procedures(id) ON DELETE CASCADE,
    parent_step_id           INTEGER      REFERENCES procedure_steps(id) ON DELETE SET NULL,

    step_number              INTEGER      NOT NULL,
    code                     VARCHAR(20)  NOT NULL,
    title                    VARCHAR(200) NOT NULL,
    description              TEXT,

    -- 结构化教学信息（JSON 字段）
    key_points               JSONB,
    key_anatomy              JSONB,
    instruments              JSONB,
    common_variations        JSONB,
    expected_duration_seconds INTEGER,

    created_at               TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at               TIMESTAMPTZ  NOT NULL DEFAULT now()
);

COMMENT ON TABLE procedure_steps IS '术式步骤（支持父子树形结构）';
COMMENT ON COLUMN procedure_steps.code IS '步骤编码，如 LC-003';
COMMENT ON COLUMN procedure_steps.parent_step_id IS '父步骤 ID（自引用），NULL 表示顶级步骤';

CREATE INDEX idx_steps_procedure ON procedure_steps(procedure_id);
CREATE INDEX idx_steps_code ON procedure_steps(code);

-- ============================================
-- 4. 原始手术视频
-- ============================================
CREATE TYPE video_status AS ENUM (
    'uploaded',
    'transcoding',
    'segmenting',
    'pending_review',
    'approved',
    'rejected'
);

CREATE TABLE video_sources (
    id                SERIAL PRIMARY KEY,
    procedure_id      INTEGER      NOT NULL REFERENCES procedures(id),

    title             VARCHAR(200),
    surgeon           VARCHAR(100),
    surgery_date      DATE,
    approach          VARCHAR(50),

    -- 文件信息
    original_filename VARCHAR(500),
    oss_key           VARCHAR(500),
    duration_seconds  FLOAT,
    resolution        VARCHAR(20),

    -- 状态
    status            video_status NOT NULL DEFAULT 'uploaded',
    quality_report    JSONB,
    error_message     VARCHAR(500),

    created_at        TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ  NOT NULL DEFAULT now()
);

COMMENT ON TABLE video_sources IS '原始手术视频';
COMMENT ON COLUMN video_sources.quality_report IS '质量检测报告 JSON';

CREATE INDEX idx_videos_procedure ON video_sources(procedure_id);
CREATE INDEX idx_videos_status ON video_sources(status);

-- ============================================
-- 5. 切割后的步骤片段
-- ============================================
CREATE TABLE video_fragments (
    id              SERIAL PRIMARY KEY,
    source_video_id INTEGER NOT NULL REFERENCES video_sources(id),
    step_id         INTEGER NOT NULL REFERENCES procedure_steps(id),

    -- 时间戳
    start_time      FLOAT   NOT NULL,
    end_time        FLOAT   NOT NULL,

    -- 文件
    oss_key         VARCHAR(500),
    duration_seconds FLOAT,

    -- MVP 2 维评分
    clarity_score     FLOAT,
    completeness_score FLOAT,

    -- 语义向量（迭代 1 启用）
    embedding         VECTOR(1536),

    -- 管理员标记
    review_status     VARCHAR(20) DEFAULT 'pending',
    quality_marking   VARCHAR(20),
    is_approved       VARCHAR(20) DEFAULT 'false',

    -- 引用计数
    usage_count       INTEGER DEFAULT 0,

    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE video_fragments IS '切割后的步骤片段（检索粒度）';
COMMENT ON COLUMN video_fragments.clarity_score IS '画面清晰度 0-10';
COMMENT ON COLUMN video_fragments.completeness_score IS '步骤完整性 0-10';
COMMENT ON COLUMN video_fragments.embedding IS '步骤描述文本的 DeepSeek Embedding 向量（1536 维）';

CREATE INDEX idx_fragments_source ON video_fragments(source_video_id);
CREATE INDEX idx_fragments_step ON video_fragments(step_id);
CREATE INDEX idx_fragments_embedding ON video_fragments
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);

-- ============================================
-- 6. VLM 分割结果
-- ============================================
CREATE TABLE segmentation_results (
    id                SERIAL PRIMARY KEY,
    video_id          INTEGER NOT NULL REFERENCES video_sources(id),

    -- 帧级别结果（VLM 原始输出）
    frame_timestamp   FLOAT,
    predicted_step    VARCHAR(10),
    confidence        VARCHAR(20) CHECK (confidence IN ('high', 'medium', 'low')),
    confidence_score  FLOAT,
    reasoning          VARCHAR(500),

    -- 合并后的片段
    is_boundary       BOOLEAN DEFAULT FALSE,
    segment_start     FLOAT,
    segment_end       FLOAT,
    segment_step_code VARCHAR(20),

    -- 审核状态
    review_status     VARCHAR(20) DEFAULT 'pending',
    admin_adjusted_start FLOAT,
    admin_adjusted_end   FLOAT,

    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE segmentation_results IS 'VLM 每帧分类结果及合并后的步骤时间轴';
COMMENT ON COLUMN segmentation_results.is_boundary IS '是否被识别为步骤边界';
COMMENT ON COLUMN segmentation_results.review_status IS 'auto_approved / manual_review / resolved';

CREATE INDEX idx_seg_video ON segmentation_results(video_id);
CREATE INDEX idx_seg_boundary ON segmentation_results(is_boundary) WHERE is_boundary = TRUE;

-- ============================================
-- 7. 管理员审核记录
-- ============================================
CREATE TABLE reviews (
    id                  SERIAL PRIMARY KEY,
    video_id            INTEGER NOT NULL REFERENCES video_sources(id) UNIQUE,
    reviewer_id         INTEGER REFERENCES users(id),

    status              VARCHAR(20) DEFAULT 'pending',
    auto_approved_count INTEGER DEFAULT 0,
    manual_review_count INTEGER DEFAULT 0,
    notes               VARCHAR(1000),

    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE reviews IS '管理员审核记录';

-- ============================================
-- 8. 用户查询记录
-- ============================================
CREATE TYPE query_intent AS ENUM (
    'full_procedure',
    'single_step',
    'step_list',
    'knowledge_qa'
);

CREATE TABLE queries (
    id                  SERIAL PRIMARY KEY,
    user_id             INTEGER NOT NULL REFERENCES users(id),

    query_text          TEXT    NOT NULL,
    intent              query_intent,
    procedure_id        INTEGER REFERENCES procedures(id),

    -- 结果
    result_video_oss_key VARCHAR(500),
    step_directory      JSONB,

    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE queries IS '用户查询记录';
COMMENT ON COLUMN queries.step_directory IS '步骤目录 JSON（章节锚点时间戳）';

CREATE INDEX idx_queries_user ON queries(user_id);

-- ============================================
-- 9. 用户反馈
-- ============================================
CREATE TABLE feedback (
    id              SERIAL PRIMARY KEY,
    user_id         INTEGER NOT NULL REFERENCES users(id),
    query_id        INTEGER NOT NULL REFERENCES queries(id),

    overall_rating  INTEGER CHECK (overall_rating >= 1 AND overall_rating <= 5),
    comment         TEXT,

    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE feedback IS '用户反馈';

CREATE INDEX idx_feedback_user ON feedback(user_id);
CREATE INDEX idx_feedback_query ON feedback(query_id);

-- ============================================
-- 完成
-- ============================================
DO $$
BEGIN
    RAISE NOTICE '✅ 所有表创建完成！当前有 % 张表。',
        (SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public');
END $$;
