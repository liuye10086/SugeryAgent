-- ============================================
-- 03_seed.sql —— 写入 LC 知识本体初始数据
-- 执行方式：
--   psql -U postgres -d surgery_agent -f 03_seed.sql
-- ============================================

-- 插入默认用户（管理员 + 测试学生）
INSERT INTO users (username, role, display_name) VALUES
    ('admin', 'admin', '管理员'),
    ('student01', 'student', '测试学生')
ON CONFLICT (username) DO NOTHING;

-- 插入术式
INSERT INTO procedures (code, name, name_en, approach, department, complications, contraindications, preoperative_assessment) VALUES
(
    'LC-001',
    '腹腔镜胆囊切除术',
    'Laparoscopic Cholecystectomy',
    '腹腔镜',
    '普外科/肝胆外科',
    '["胆管损伤", "出血", "胆漏", "感染", "胆囊动脉损伤"]'::jsonb,
    '["严重凝血障碍", "广泛腹腔粘连", "不能耐受气腹", "严重心肺功能不全"]'::jsonb,
    '["腹部B超", "肝功能", "凝血功能", "血常规", "MRCP（必要时）"]'::jsonb
)
ON CONFLICT (code) DO NOTHING;

-- 获取 procedure_id
DO $$
DECLARE
    proc_id INTEGER;
BEGIN
    SELECT id INTO proc_id FROM procedures WHERE code = 'LC-001';

    -- 插入 12 个步骤
    INSERT INTO procedure_steps
        (procedure_id, step_number, code, title, key_points, key_anatomy, instruments, common_variations, expected_duration_seconds)
    VALUES
    (
        proc_id, 1, 'LC-001', '建立气腹与置入Trocar',
        '["脐下/脐上弧形切口约1cm", "Veress针穿刺确认进入腹腔（注水试验/抽吸试验/压力监测）", "建立CO₂气腹，压力维持12-15mmHg", "置入10mm Trocar（主操作孔）", "腹腔镜镜头入腹探查穿刺点", "在腹腔镜监视下置入其余Trocar"]'::jsonb,
        '["脐部筋膜", "腹白线", "腹直肌鞘"]'::jsonb,
        '["Veress针", "10mm Trocar ×2", "5mm Trocar ×2", "腹腔镜镜头（30°斜镜）"]'::jsonb,
        NULL,
        300
    ),
    (
        proc_id, 2, 'LC-002', '腹腔探查',
        '["360°腹腔全面探查", "评估胆囊炎症、粘连程度", "确认有无其他腹腔病变", "判断能否安全完成腹腔镜手术（必要时中转开腹）"]'::jsonb,
        '["肝脏", "胆囊", "肝十二指肠韧带", "胃", "十二指肠", "横结肠"]'::jsonb,
        '["腹腔镜镜头", "无损伤抓钳"]'::jsonb,
        NULL,
        120
    ),
    (
        proc_id, 3, 'LC-003', 'Calot三角解剖',
        '["抓钳提起胆囊底部/颈部，显露Calot三角区域", "电钩或超声刀沿胆囊壶腹向下分离浆膜层", "逐层打开Calot三角前方的腹膜", "分离出胆囊管和胆囊动脉的大致走行", "注意保护胆总管和肝总管"]'::jsonb,
        '["Calot三角", "胆囊管", "胆囊动脉", "肝总管", "胆总管", "胆囊壶腹（Hartmann囊）"]'::jsonb,
        '["电钩", "超声刀", "分离钳", "抓钳"]'::jsonb,
        '["副肝管", "胆囊动脉起源变异（可来自右肝动脉、肝固有动脉等）"]'::jsonb,
        300
    ),
    (
        proc_id, 4, 'LC-004', '分离胆囊动脉',
        '["在Calot三角内钝性+锐性分离", "充分游离胆囊动脉至胆囊壁的入肌点", "确认动脉走向，避免误伤右肝动脉", "骨骼化胆囊动脉（清除周围脂肪淋巴组织）"]'::jsonb,
        '["胆囊动脉", "右肝动脉", "Calot三角淋巴结"]'::jsonb,
        '["电钩", "分离钳", "直角钳"]'::jsonb,
        '["双胆囊动脉", "胆囊动脉起源于右肝动脉近端"]'::jsonb,
        240
    ),
    (
        proc_id, 5, 'LC-005', '分离胆囊管',
        '["继续向胆总管方向游离胆囊管", "清晰显露胆囊管与胆总管汇合部", "确认胆囊管无残余结石（触摸/挤压）", "胆囊管骨骼化约1-1.5cm"]'::jsonb,
        '["胆囊管", "胆总管", "肝总管", "胆囊管-胆总管汇合部"]'::jsonb,
        '["分离钳", "电钩", "直角钳"]'::jsonb,
        '["胆囊管并行于胆总管", "胆囊管汇入右肝管", "短胆囊管"]'::jsonb,
        240
    ),
    (
        proc_id, 6, 'LC-006', 'Critical View of Safety（CVS）确认',
        '["确认Calot三角完全裸化（脂肪和纤维组织清除干净）", "确认仅胆囊管和胆囊动脉两支结构进入胆囊", "确认胆囊床下1/3已从肝脏游离", "确认可清晰看到胆囊管汇入胆总管的位置", "这是预防胆管损伤的关键步骤，必须严格执行", "如无法获得满意CVS视野，应行术中胆道造影或中转开腹"]'::jsonb,
        '["胆囊管", "胆囊动脉", "胆总管", "肝总管", "胆囊床下1/3"]'::jsonb,
        '["30°斜镜（利用角度观察）", "分离钳"]'::jsonb,
        NULL,
        180
    ),
    (
        proc_id, 7, 'LC-007', '夹闭并离断胆囊动脉',
        '["CVS确认满意后，在近胆囊侧用钛夹或Hem-o-lok夹闭胆囊动脉", "近端双重夹闭，远端单夹", "剪刀离断胆囊动脉", "确认断端无出血"]'::jsonb,
        '["胆囊动脉近端", "胆囊动脉远端"]'::jsonb,
        '["钛夹/Hem-o-lok夹", "剪刀", "施夹钳"]'::jsonb,
        NULL,
        180
    ),
    (
        proc_id, 8, 'LC-008', '夹闭并离断胆囊管',
        '["在距胆总管约0.5-1cm处以钛夹或Hem-o-lok夹闭胆囊管近端", "近端双重夹闭，远端单夹", "剪刀离断胆囊管", "检查断端有无胆漏"]'::jsonb,
        '["胆囊管近端", "胆总管", "胆囊管-胆总管汇合部"]'::jsonb,
        '["钛夹/Hem-o-lok夹", "剪刀", "施夹钳"]'::jsonb,
        NULL,
        180
    ),
    (
        proc_id, 9, 'LC-009', '剥离胆囊床',
        '["电钩/超声刀沿肝胆囊板逐层分离", "保持剥离面位于胆囊浆膜下层（避免进入肝实质）", "牵引调节张力，保持剥离面清晰", "彻底止血处理胆囊床创面"]'::jsonb,
        '["胆囊床（Cantlie线）", "肝实质", "胆囊静脉丛"]'::jsonb,
        '["电钩", "超声刀", "抓钳"]'::jsonb,
        NULL,
        300
    ),
    (
        proc_id, 10, 'LC-010', '取出胆囊',
        '["将胆囊装入取物袋", "从10mm穿刺孔取出", "必要时扩大切口或分块取出", "检查胆囊完整性，确认无残留"]'::jsonb,
        '["胆囊完整标本"]'::jsonb,
        '["取物袋", "抓钳"]'::jsonb,
        NULL,
        180
    ),
    (
        proc_id, 11, 'LC-011', '冲洗止血与放置引流',
        '["生理盐水冲洗腹腔", "再次检查胆囊床、胆囊动脉残端、胆囊管残端", "电凝或氩气刀止血", "视情况决定是否放置腹腔引流管", "引流管自右腋前线穿刺孔引出固定"]'::jsonb,
        '["胆囊床", "胆囊动脉残端", "胆囊管残端", "肝下间隙"]'::jsonb,
        '["冲洗吸引器", "电凝钩", "腹腔引流管"]'::jsonb,
        NULL,
        300
    ),
    (
        proc_id, 12, 'LC-012', '关腹',
        '["腹腔镜监视下拔除各Trocar", "排出CO₂气体", "10mm切口筋膜层缝合（防止切口疝）", "皮下组织缝合", "皮肤切口皮内缝合或胶带闭合"]'::jsonb,
        '["筋膜层", "皮下组织", "皮肤"]'::jsonb,
        '["持针器", "缝线（可吸收线）", "皮内缝合器"]'::jsonb,
        NULL,
        240
    )
    ON CONFLICT DO NOTHING;

    RAISE NOTICE '✅ 术式 LC-001 + 12 个步骤已入库';
END $$;

-- 验证
SELECT p.code, p.name, count(ps.id) AS step_count
FROM procedures p
LEFT JOIN procedure_steps ps ON ps.procedure_id = p.id
GROUP BY p.id;

SELECT ps.step_number, ps.code, ps.title, ps.expected_duration_seconds
FROM procedure_steps ps
JOIN procedures p ON p.id = ps.procedure_id
WHERE p.code = 'LC-001'
ORDER BY ps.step_number;
