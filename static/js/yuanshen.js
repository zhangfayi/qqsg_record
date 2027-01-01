// === 元神系统 ===

const growthOptions = [
    '白平庸', '绿平庸', '蓝平庸', '紫平庸',
    '白尚可', '绿尚可', '蓝尚可', '紫尚可',
    '白良好', '绿良好', '蓝良好', '紫良好',
    '白优秀', '绿优秀', '蓝优秀', '紫优秀',
    '白卓越', '绿卓越', '蓝卓越', '紫卓越',
    '白至尊', '绿至尊', '蓝至尊', '紫至尊',
    '白天人', '绿天人', '蓝天人', '紫天人',
    '白无双', '绿无双', '蓝无双', '紫无双',
    '白修罗', '绿修罗', '蓝修罗', '紫修罗'
];

const yuanshenSkillOptions = [
    '破甲低级', '破甲高级', '嗜血高级', '嗜血低级', '乱舞低级',
    '雪恨高级', '雪恨低级', '强悍高级', '冷峻低级', '围剿低级',
    '祭魂低级', '沉稳低级', '拾取低级', '法术连击', '青龙摆尾(仿)',
    '狂野怒火', '铜台锁梦', '春风拂袖', '水佩风裳', '武神附体',
    '青龙摆尾', '百炼真气', '万箭齐发', '当阳怒吼', '燕人霸气',
    '蛇矛乱舞', '酒助战意', '皮糙肉厚', '真气绵延', '助阵军魂',
    '死里求生', '豪门意气', '不动如山', '浩然正气', '琴铃和鸣',
    '琴心剑胆', '雄姿英发', '真·青龙摆尾', '真·百炼真气',
    '真·万箭齐发', '真·当阳怒吼', '真·燕人霸气', '真·蛇矛乱舞',
    '真·酒助战意', '真·皮糙肉厚', '真·真气绵延', '真·助阵军魂',
    '真·死里求生', '真·豪门意气', '真·不动如山', '真·浩然正气',
    '真·法术连击', '真·铜台锁梦', '真·春风拂袖', '真·水佩风裳',
    '真·洛水之波', '真·轻云蔽月', '真·文鱼腾跃', '真·琴铃和鸣',
    '真·琴心剑胆', '真·雄姿英发'
];

const yuanshenSpecialOptions = [
    '奋进-冷峻', '奋进-雪恨', '奋进-破甲', '健壮', '气绝',
    '猛击', '咒术', '奋进-嗜血', '混乱', '强化-青龙摆尾',
    '强化-百炼真气', '强化-万箭齐发', '强化-燕人霸气', '强化-蛇矛乱舞'
];

const yuanshenNames = [
    '蟹行统领', '荆州偏将', '三足金乌', '邓茂', '波才', '于毒',
    '张曼成', '何曼', '张梁', '张角', '潘凤', '张鲁',
    '大乔', '周瑜', '关羽', '黄忠', '张飞', '马超', '赵云',
    '夏侯惇', '陆逊', '真·黄忠', '真·张飞', '真·马超',
    '真·赵云', '真·夏侯惇', '真·陆逊', '真·大乔',
    '真·周瑜', '洛神·甄宓'
];

const defaultYuanshenNames = new Set(yuanshenNames);

const growthColorMap = Object.fromEntries(growthOptions.map(option => [
    option,
    {
        '白': 'growth-white',
        '绿': 'growth-green',
        '蓝': 'growth-blue',
        '紫': 'growth-purple'
    }[option[0]] || ''
]));

let yuanshenExtraRowSeq = 0;
const loadedYuanshenExtraOptionFields = new Set();

const yuanshenExtraAttributeFields = [
    { field: 'level', label: '等级', type: 'int' },
    { field: 'tier', label: '阶层', type: 'int' },
    { field: 'rating', label: '评价', type: 'text' },
    { field: 'luck', label: '幸运', type: 'int' },
    { field: 'four_symbol', label: '四象', type: 'text' },
    { field: 'remaining_points', label: '剩余点', type: 'int' },
    { field: 'essence', label: '精粹', type: 'int' },
    { field: 'total_fusion', label: '总融合', type: 'int' },
    { field: 'physical_attack_growth_value', label: '物攻成长值', type: 'float' },
    { field: 'magic_attack_growth_value', label: '法攻成长值', type: 'float' },
    { field: 'physical_defense_growth_value', label: '物防成长值', type: 'float' },
    { field: 'magic_defense_growth_value', label: '法防成长值', type: 'float' },
    { field: 'attack_match_growth_value', label: '攻配成长值', type: 'float' },
    { field: 'defense_match_growth_value', label: '防配成长值', type: 'float' },
    { field: 'physical_attack_percent', label: '物攻百分比', type: 'float' },
    { field: 'magic_attack_percent', label: '法攻百分比', type: 'float' },
    { field: 'physical_defense_percent', label: '物防百分比', type: 'float' },
    { field: 'magic_defense_percent', label: '法防百分比', type: 'float' },
    { field: 'attack_match_percent', label: '攻配百分比', type: 'float' },
    { field: 'defense_match_percent', label: '防配百分比', type: 'float' },
    { field: 'physical_attack_base_points', label: '物攻基础点', type: 'float' },
    { field: 'magic_attack_base_points', label: '法攻基础点', type: 'float' },
    { field: 'physical_defense_base_points', label: '物防基础点', type: 'float' },
    { field: 'magic_defense_base_points', label: '法防基础点', type: 'float' },
    { field: 'attack_match_base_points', label: '攻配基础点', type: 'float' },
    { field: 'defense_match_base_points', label: '防配基础点', type: 'float' },
    { field: 'physical_attack_extra_points', label: '物攻附加点', type: 'float' },
    { field: 'magic_attack_extra_points', label: '法攻附加点', type: 'float' },
    { field: 'physical_defense_extra_points', label: '物防附加点', type: 'float' },
    { field: 'magic_defense_extra_points', label: '法防附加点', type: 'float' },
    { field: 'attack_match_extra_points', label: '攻配附加点', type: 'float' },
    { field: 'defense_match_extra_points', label: '防配附加点', type: 'float' },
    { field: 'physical_attack_pill', label: '物攻丸子', type: 'float' },
    { field: 'magic_attack_pill', label: '法攻丸子', type: 'float' },
    { field: 'physical_defense_pill', label: '物防丸子', type: 'float' },
    { field: 'magic_defense_pill', label: '法防丸子', type: 'float' },
    { field: 'physical_attack_rating', label: '物攻评价', type: 'text' },
    { field: 'magic_attack_rating', label: '法攻评价', type: 'text' },
    { field: 'physical_defense_rating', label: '物防评价', type: 'text' },
    { field: 'magic_defense_rating', label: '法防评价', type: 'text' },
    { field: 'attack_match_rating', label: '攻配评价', type: 'text' },
    { field: 'defense_match_rating', label: '防配评价', type: 'text' }
].map(config => ({
    ...config,
    addId: `yuanshenAddExtraSource_${config.field}`,
    searchId: `yuanshenSearchExtraSource_${config.field}`
}));

let yuanshenOcrImageFile = null;
let yuanshenOcrParsedFields = null;
let yuanshenOcrPreviewUrl = '';

const yuanshenOcrFieldLabels = {
    name: '元神名称',
    physical_attack_growth: '物攻成长',
    magic_attack_growth: '法攻成长',
    physical_defense_growth: '物防成长',
    magic_defense_growth: '法防成长',
    attack_match_growth: '攻配成长',
    defense_match_growth: '防配成长',
    skill_1: '技能1',
    skill_2: '技能2',
    skill_3: '技能3',
    skill_4: '技能4',
    skill_5: '技能5',
    special_1: '特技1',
    special_2: '特技2',
    special_3: '特技3'
};

const yuanshenOcrGrowthValueKeys = new Set([
    'physical_attack_growth_value',
    'magic_attack_growth_value',
    'physical_defense_growth_value',
    'magic_defense_growth_value',
    'attack_match_growth_value',
    'defense_match_growth_value',
    'skill_1_score',
    'skill_2_score',
    'skill_3_score',
    'skill_4_score',
    'skill_5_score',
    'special_1_score',
    'special_2_score',
    'special_3_score'
]);

function hideYuanshenNameOptions(listId) {
    document.getElementById(listId).style.display = 'none';
}

function renderYuanshenNameOptions(config, showAll = false) {
    const input = document.getElementById(config.inputId);
    const list = document.getElementById(config.listId);
    const keyword = input.value.trim();
    const names = showAll || !keyword
        ? yuanshenNames
        : yuanshenNames.filter(name => name.includes(keyword));

    list.innerHTML = '';
    names.forEach(name => {
        const option = document.createElement('div');
        option.className = 'autocomplete-option';
        option.textContent = name;
        option.addEventListener('mousedown', event => {
            event.preventDefault();
            input.value = name;
            hideYuanshenNameOptions(config.listId);
        });
        list.appendChild(option);
    });
    list.style.display = names.length > 0 ? 'block' : 'none';
}

function setupYuanshenNameAutocomplete(config) {
    const input = document.getElementById(config.inputId);
    document.getElementById(config.toggleId).addEventListener('mousedown', event => {
        event.preventDefault();
        renderYuanshenNameOptions(config, true);
    });
    input.addEventListener('input', () => {
        renderYuanshenNameOptions(config);
    });
    input.addEventListener('focus', () => {
        if (input.value.trim()) {
            renderYuanshenNameOptions(config);
        }
    });
}

function setupGrowthSelects() {
    const selectIds = [
        'yuanshenAddPhysicalAttackGrowth', 'yuanshenAddMagicAttackGrowth',
        'yuanshenAddPhysicalDefenseGrowth', 'yuanshenAddMagicDefenseGrowth',
        'yuanshenAddAttackMatchGrowth', 'yuanshenAddDefenseMatchGrowth',
        'yuanshenSearchPhysicalAttackGrowth', 'yuanshenSearchMagicAttackGrowth',
        'yuanshenSearchPhysicalDefenseGrowth', 'yuanshenSearchMagicDefenseGrowth',
        'yuanshenSearchAttackMatchGrowth', 'yuanshenSearchDefenseMatchGrowth'
    ];
    selectIds.forEach(id => {
        const select = document.getElementById(id);
        growthOptions.forEach(value => {
            const option = document.createElement('option');
            option.value = value;
            option.textContent = value;
            select.appendChild(option);
        });
    });
}

function getSelectedYuanshenSkills(containerId) {
    return Array.from(document.querySelectorAll(`#${containerId} input[type="checkbox"]:checked`))
        .map(input => input.value);
}

function updateYuanshenSkillPickerState(containerId, countId, maxSkills = null, itemLabel = '技能', emptyText = '选择技能') {
    const selected = getSelectedYuanshenSkills(containerId);
    const container = document.getElementById(containerId);
    const group = container.closest('.skill-form-group');
    const toggle = group.querySelector('.skill-dropdown-toggle');
    const limitReached = maxSkills !== null && selected.length >= maxSkills;
    container.querySelectorAll('.skill-option').forEach(label => {
        const input = label.querySelector('input');
        const disabled = limitReached && !input.checked;
        input.disabled = disabled;
        label.classList.toggle('disabled', disabled);
    });
    const countText = maxSkills === null
        ? `已选择 ${selected.length} 个${itemLabel}`
        : `已选择 ${selected.length}/${maxSkills}`;
    document.getElementById(countId).textContent = countText;
    toggle.textContent = selected.length > 0 ? selected.join('，') : emptyText;
}

function clearYuanshenSkillPicker(containerId, countId, maxSkills = null, itemLabel = '技能', emptyText = '选择技能') {
    document.querySelectorAll(`#${containerId} input[type="checkbox"]`).forEach(input => {
        input.checked = false;
        input.disabled = false;
    });
    updateYuanshenSkillPickerState(containerId, countId, maxSkills, itemLabel, emptyText);
}

function setYuanshenPickerValues(containerId, countId, values, maxSkills = null, itemLabel = '技能', emptyText = '选择技能') {
    const valueSet = new Set(values.filter(Boolean));
    document.querySelectorAll(`#${containerId} input[type="checkbox"]`).forEach(input => {
        input.checked = valueSet.has(input.value);
        input.disabled = false;
    });
    updateYuanshenSkillPickerState(containerId, countId, maxSkills, itemLabel, emptyText);
}

function setupYuanshenSkillPicker(containerId, countId, maxSkills = null, options = yuanshenSkillOptions, itemLabel = '技能', emptyText = '选择技能') {
    const container = document.getElementById(containerId);
    const group = container.closest('.skill-form-group');
    const panel = document.createElement('div');
    const toggle = document.createElement('button');

    toggle.type = 'button';
    toggle.className = 'skill-dropdown-toggle';
    toggle.textContent = emptyText;
    panel.className = 'skill-picker-panel';
    container.classList.add('skill-picker-grid');

    container.parentNode.insertBefore(toggle, container);
    container.parentNode.insertBefore(panel, container);
    panel.appendChild(container);

    toggle.addEventListener('click', event => {
        event.preventDefault();
        document.querySelectorAll('.skill-form-group.open').forEach(openGroup => {
            if (openGroup !== group) {
                openGroup.classList.remove('open');
            }
        });
        group.classList.toggle('open');
    });

    container.innerHTML = '';
    options.forEach(skill => {
        const label = document.createElement('label');
        label.className = 'skill-option';

        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.value = skill;
        checkbox.addEventListener('change', () => {
            updateYuanshenSkillPickerState(containerId, countId, maxSkills, itemLabel, emptyText);
        });

        const text = document.createElement('span');
        text.textContent = skill;

        label.appendChild(checkbox);
        label.appendChild(text);
        container.appendChild(label);
    });
    updateYuanshenSkillPickerState(containerId, countId, maxSkills, itemLabel, emptyText);
}

document.addEventListener('click', event => {
    if (!event.target.closest('.skill-form-group')) {
        document.querySelectorAll('.skill-form-group.open').forEach(group => {
            group.classList.remove('open');
        });
    }
});

function getYuanshenSkillList(item) {
    return [item.skill_1, item.skill_2, item.skill_3, item.skill_4, item.skill_5].filter(Boolean);
}

function getYuanshenSpecialList(item) {
    return [item.special_1, item.special_2, item.special_3].filter(Boolean);
}

function formatGrowthAttr(value) {
    if (!value) return '';
    const cls = growthColorMap[value] || '';
    return `<span class="${cls}">${value}</span>`;
}

function ensureYuanshenExtraOptionSources() {
    if (document.getElementById('yuanshenExtraOptionSources')) return;
    const container = document.createElement('div');
    container.id = 'yuanshenExtraOptionSources';
    container.className = 'extra-option-sources';
    yuanshenExtraAttributeFields.forEach(fieldConfig => {
        ['addId', 'searchId'].forEach(idKey => {
            const select = document.createElement('select');
            select.id = fieldConfig[idKey];
            const option = document.createElement('option');
            option.value = '';
            option.textContent = idKey === 'addId' ? '不选择' : '全部';
            select.appendChild(option);
            container.appendChild(select);
        });
    });
    document.body.appendChild(container);
}

function parseYuanshenExtraValue(fieldConfig, rawValue) {
    if (!rawValue) return null;
    if (fieldConfig.type === 'int') {
        const value = parseInt(rawValue, 10);
        return Number.isNaN(value) ? null : value;
    }
    if (fieldConfig.type === 'float') {
        const value = parseFloat(rawValue);
        return Number.isNaN(value) ? null : value;
    }
    return rawValue;
}

function getYuanshenExtraContainer(mode) {
    return document.getElementById(mode === 'add' ? 'yuanshenAddExtraAttrs' : 'yuanshenSearchExtraAttrs');
}

function getYuanshenExtraRowValues(mode) {
    return Array.from(getYuanshenExtraContainer(mode).querySelectorAll('.equipment-extra-row'))
        .map(row => {
            const fieldName = row.querySelector('.yuanshen-extra-field')?.value;
            const fieldConfig = yuanshenExtraAttributeFields.find(item => item.field === fieldName);
            const rawValue = row.querySelector('.yuanshen-extra-value')?.value.trim();
            if (!fieldConfig || !rawValue) return null;
            const value = parseYuanshenExtraValue(fieldConfig, rawValue);
            return value === null ? null : { fieldConfig, value };
        })
        .filter(Boolean);
}

function applyYuanshenExtraAttributesToData(data, mode) {
    getYuanshenExtraRowValues(mode).forEach(({ fieldConfig, value }) => {
        data[fieldConfig.field] = value;
    });
}

function appendYuanshenExtraParams(params) {
    getYuanshenExtraRowValues('search').forEach(({ fieldConfig, value }) => {
        params.append(fieldConfig.field, value);
    });
}

function appendYuanshenExtraAttrParts(attrParts, item) {
    yuanshenExtraAttributeFields.forEach(fieldConfig => {
        const value = item[fieldConfig.field];
        if (value === null || value === undefined || value === '') return;
        attrParts.push(`${fieldConfig.label}：${value}`);
    });
}

function createYuanshenExtraFieldSelect(mode, selectedField = '') {
    const select = document.createElement('select');
    select.className = 'yuanshen-extra-field';
    select.id = `${mode}YuanshenExtraField${yuanshenExtraRowSeq}`;
    select.innerHTML = '<option value="">选择属性</option>';
    yuanshenExtraAttributeFields.forEach(fieldConfig => {
        const option = document.createElement('option');
        option.value = fieldConfig.field;
        option.textContent = fieldConfig.label;
        select.appendChild(option);
    });
    select.value = selectedField;
    return select;
}

function createYuanshenExtraValueSelect(mode, fieldConfig, selectedValue = '') {
    const select = document.createElement('select');
    select.className = 'yuanshen-extra-value';
    select.id = `${mode}YuanshenExtraValue${yuanshenExtraRowSeq}`;
    if (!fieldConfig) {
        select.innerHTML = '<option value="">先选择属性</option>';
        select.disabled = true;
        return select;
    }
    const sourceId = mode === 'add' ? fieldConfig.addId : fieldConfig.searchId;
    Array.from(document.getElementById(sourceId)?.options || []).forEach(sourceOption => {
        const option = document.createElement('option');
        option.value = sourceOption.value;
        option.textContent = sourceOption.textContent;
        select.appendChild(option);
    });
    select.value = String(selectedValue ?? '');
    return select;
}

async function loadYuanshenExtraOptions(fieldConfig) {
    if (!fieldConfig || loadedYuanshenExtraOptionFields.has(fieldConfig.field) || typeof loadUserOptions !== 'function') {
        return;
    }
    await loadUserOptions('yuanshen', fieldConfig.field);
    loadedYuanshenExtraOptionFields.add(fieldConfig.field);
}

async function renderYuanshenExtraValueSelect(row, mode, selectedValue = '') {
    const fieldName = row.querySelector('.yuanshen-extra-field')?.value;
    const fieldConfig = yuanshenExtraAttributeFields.find(item => item.field === fieldName);
    const valueGroup = row.querySelector('.yuanshen-extra-value-group');
    valueGroup.innerHTML = '<label>属性值</label>';
    await loadYuanshenExtraOptions(fieldConfig);
    const valueSelect = createYuanshenExtraValueSelect(mode, fieldConfig, selectedValue);
    valueGroup.appendChild(valueSelect);
    if (typeof enhanceCustomSelect === 'function') {
        enhanceCustomSelect(valueSelect);
    }
    if (selectedValue !== '' && fieldConfig && typeof setSelectCustomValue === 'function') {
        setSelectCustomValue(valueSelect, String(selectedValue));
        refreshCustomSelect(valueSelect);
    }
}

function addYuanshenExtraRow(mode, selectedField = '', selectedValue = '') {
    const container = getYuanshenExtraContainer(mode);
    const row = document.createElement('div');
    row.className = 'equipment-extra-row';
    const fieldGroup = document.createElement('div');
    fieldGroup.className = 'form-group';
    fieldGroup.innerHTML = '<label>属性名</label>';
    const fieldSelect = createYuanshenExtraFieldSelect(mode, selectedField);
    fieldGroup.appendChild(fieldSelect);
    const valueGroup = document.createElement('div');
    valueGroup.className = 'form-group yuanshen-extra-value-group';
    const removeButton = document.createElement('button');
    removeButton.type = 'button';
    removeButton.className = 'btn-danger equipment-extra-remove';
    removeButton.textContent = '删除';
    removeButton.addEventListener('click', () => {
        row.remove();
        if (container.querySelectorAll('.equipment-extra-row').length === 0) {
            addYuanshenExtraRow(mode);
        }
    });
    row.appendChild(fieldGroup);
    row.appendChild(valueGroup);
    row.appendChild(removeButton);
    container.appendChild(row);
    yuanshenExtraRowSeq += 1;
    if (typeof enhanceCustomSelect === 'function') {
        enhanceCustomSelect(fieldSelect);
    }
    fieldSelect.addEventListener('change', () => renderYuanshenExtraValueSelect(row, mode));
    renderYuanshenExtraValueSelect(row, mode, selectedValue);
}

function resetYuanshenExtraRows(mode) {
    getYuanshenExtraContainer(mode).innerHTML = '';
    addYuanshenExtraRow(mode);
}

function refreshYuanshenExtraRows(mode) {
    getYuanshenExtraContainer(mode).querySelectorAll('.equipment-extra-row').forEach(row => {
        const currentValue = row.querySelector('.yuanshen-extra-value')?.value || '';
        renderYuanshenExtraValueSelect(row, mode, currentValue);
    });
}

async function saveYuanshenExtraOptions(mode) {
    if (typeof saveOptionItems !== 'function') {
        showMessage(mode === 'add' ? 'yuanshenAddMessage' : 'yuanshenSearchResult', '选项功能还没加载完成，请稍后再试', 'error');
        return;
    }
    const items = getYuanshenExtraRowValues(mode).map(({ fieldConfig, value }) => ({
        module: 'yuanshen',
        field: fieldConfig.field,
        value: String(value)
    }));
    const messageId = mode === 'add' ? 'yuanshenAddMessage' : 'yuanshenSearchResult';
    if (items.length === 0) {
        showMessage(messageId, '请先填写至少一个附加属性选项', 'error');
        return;
    }
    await saveOptionItems(items);
    refreshYuanshenExtraRows(mode);
    showMessage(messageId, '附加属性选项已保存，下次可以从下拉框选择', 'success');
}

function escapeYuanshenHtml(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    }[char]));
}

function setYuanshenOcrImage(file) {
    if (!file || !file.type.startsWith('image/')) {
        showMessage('yuanshenOcrMessage', '请上传或粘贴图片文件', 'error');
        return;
    }
    yuanshenOcrImageFile = file;
    yuanshenOcrParsedFields = null;
    document.getElementById('yuanshenOcrApply').disabled = true;
    document.getElementById('yuanshenOcrRawText').value = '';
    document.getElementById('yuanshenOcrFields').innerHTML = '';
    if (yuanshenOcrPreviewUrl) {
        URL.revokeObjectURL(yuanshenOcrPreviewUrl);
    }
    yuanshenOcrPreviewUrl = URL.createObjectURL(file);
    const preview = document.getElementById('yuanshenOcrPreview');
    preview.src = yuanshenOcrPreviewUrl;
    preview.style.display = 'block';
    document.getElementById('yuanshenOcrPlaceholder').style.display = 'none';
}

function renderYuanshenOcrFields(fields, warnings = []) {
    const fieldBox = document.getElementById('yuanshenOcrFields');
    const chips = Object.entries(fields || {})
        .filter(([key]) => key !== 'ocr_note' && !yuanshenOcrGrowthValueKeys.has(key))
        .map(([key, value]) => {
            const rawValue = fields[`${key}_value`];
            const score = fields[`${key}_score`];
            const suffix = rawValue ? ` (${rawValue})` : score ? ` (相似度 ${score})` : '';
            return `<span class="equipment-ocr-chip">${yuanshenOcrFieldLabels[key] || key}: ${escapeYuanshenHtml(String(value))}${escapeYuanshenHtml(suffix)}</span>`;
        });
    warnings.forEach(warning => {
        chips.push(`<span class="equipment-ocr-chip">${escapeYuanshenHtml(warning)}</span>`);
    });
    if (fields?.ocr_note) {
        chips.push(`<span class="equipment-ocr-chip">${escapeYuanshenHtml(fields.ocr_note)}</span>`);
    }
    fieldBox.innerHTML = chips.length ? chips.join('') : '<span class="equipment-ocr-chip">未识别到可填字段</span>';
}

function setYuanshenSelectValue(id, value) {
    if (value === undefined || value === null || value === '') return;
    const select = document.getElementById(id);
    if (typeof setSelectCustomValue === 'function') {
        const existingText = Array.from(select.options).find(option => option.value === String(value))?.textContent || String(value);
        setSelectCustomValue(select, String(value), existingText);
    } else {
        select.value = String(value);
    }
    select.dispatchEvent(new Event('change', { bubbles: true }));
}

function applyYuanshenOcrFields() {
    if (!yuanshenOcrParsedFields) return;
    const fields = yuanshenOcrParsedFields;
    if (fields.name) {
        document.getElementById('yuanshenAddName').value = fields.name;
    }
    [
        ['yuanshenAddPhysicalAttackGrowth', fields.physical_attack_growth],
        ['yuanshenAddMagicAttackGrowth', fields.magic_attack_growth],
        ['yuanshenAddPhysicalDefenseGrowth', fields.physical_defense_growth],
        ['yuanshenAddMagicDefenseGrowth', fields.magic_defense_growth],
        ['yuanshenAddAttackMatchGrowth', fields.attack_match_growth],
        ['yuanshenAddDefenseMatchGrowth', fields.defense_match_growth]
    ].forEach(([id, value]) => setYuanshenSelectValue(id, value));
    setYuanshenPickerValues('yuanshenAddSkills', 'yuanshenAddSkillCount', [
        fields.skill_1,
        fields.skill_2,
        fields.skill_3,
        fields.skill_4,
        fields.skill_5
    ], 5);
    setYuanshenPickerValues('yuanshenAddSpecials', 'yuanshenAddSpecialCount', [
        fields.special_1,
        fields.special_2,
        fields.special_3
    ], 3, '特技', '选择特技');
    refreshCustomSelects();
    showMessage('yuanshenOcrMessage', '已填入表单，请核对后填写价格', 'success');
}

async function recognizeYuanshenOcrImage() {
    if (!yuanshenOcrImageFile) {
        showMessage('yuanshenOcrMessage', '请先选择或粘贴元神截图', 'error');
        return;
    }
    const button = document.getElementById('yuanshenOcrRun');
    button.disabled = true;
    button.textContent = '识别中...';
    const formData = new FormData();
    formData.append('image', yuanshenOcrImageFile);
    const engine = document.getElementById('yuanshenOcrEngine')?.value || 'template';
    try {
        const response = await fetch(`${YUANSHEN_API}/ocr?icon_engine=${encodeURIComponent(engine)}`, {
            method: 'POST',
            body: formData
        });
        const result = await response.json();
        if (!response.ok) {
            showMessage('yuanshenOcrMessage', `识别失败: ${result.detail || '未知错误'}`, 'error');
            return;
        }
        yuanshenOcrParsedFields = result.fields || {};
        document.getElementById('yuanshenOcrRawText').value = result.raw_text || '';
        renderYuanshenOcrFields(yuanshenOcrParsedFields, result.warnings || []);
        document.getElementById('yuanshenOcrApply').disabled = Object.keys(yuanshenOcrParsedFields)
            .filter(key => key !== 'ocr_note' && !yuanshenOcrGrowthValueKeys.has(key)).length === 0;
        const engineText = result.icon_engine === 'cnn' ? 'CNN' : '模板';
        showMessage('yuanshenOcrMessage', `识别完成（${engineText}），请核对后填入表单`, 'success');
    } catch (error) {
        showMessage('yuanshenOcrMessage', `网络错误: ${error.message}`, 'error');
    } finally {
        button.disabled = false;
        button.textContent = '识别截图';
    }
}

function setupYuanshenOcr() {
    const fileInput = document.getElementById('yuanshenOcrImage');
    if (!fileInput) return;
    fileInput.addEventListener('change', event => {
        setYuanshenOcrImage(event.target.files[0]);
    });
    document.getElementById('yuanshenOcrRun').addEventListener('click', recognizeYuanshenOcrImage);
    document.getElementById('yuanshenOcrApply').addEventListener('click', applyYuanshenOcrFields);
    document.addEventListener('paste', event => {
        if (!document.getElementById('pageYuanshen').classList.contains('active')) return;
        const imageItem = Array.from(event.clipboardData?.items || []).find(item => item.type.startsWith('image/'));
        if (!imageItem) return;
        setYuanshenOcrImage(imageItem.getAsFile());
        showMessage('yuanshenOcrMessage', '已读取粘贴截图，可以开始识别', 'success');
    });
}

function updateYuanshenPriceInputClass() {
    const input = document.getElementById('yuanshenAddPrice');
    input.classList.remove(...priceClasses);
    if (input.value) {
        input.classList.add(getPriceClass(Number(input.value)));
    }
}

function limitYuanshenPriceInput() {
    const input = document.getElementById('yuanshenAddPrice');
    input.value = input.value.replace(/\D/g, '').slice(0, 11);
    if (Number(input.value) > MAX_PRICE) {
        input.value = String(MAX_PRICE);
    }
    updateYuanshenPriceInputClass();
}

document.getElementById('yuanshenAddPrice').addEventListener('input', limitYuanshenPriceInput);

document.getElementById('yuanshenAddForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = {
        name: document.getElementById('yuanshenAddName').value,
        price: parseFloat(document.getElementById('yuanshenAddPrice').value)
    };
    if (data.price > MAX_PRICE) {
        showMessage('yuanshenAddMessage', '价格不能超过100亿', 'error');
        return;
    }
    const fusion = document.getElementById('yuanshenAddFusion').value;
    if (fusion) data.fusion = parseInt(fusion);
    const selectedSkills = getSelectedYuanshenSkills('yuanshenAddSkills');
    if (selectedSkills.length === 0) {
        showMessage('yuanshenAddMessage', '请至少选择1个技能', 'error');
        return;
    }
    if (selectedSkills.length > 5) {
        showMessage('yuanshenAddMessage', '技能最多选择5个', 'error');
        return;
    }
    selectedSkills.forEach((skill, index) => {
        data[`skill_${index + 1}`] = skill;
    });
    const selectedSpecials = getSelectedYuanshenSkills('yuanshenAddSpecials');
    if (selectedSpecials.length > 3) {
        showMessage('yuanshenAddMessage', '特技最多选择3个', 'error');
        return;
    }
    selectedSpecials.forEach((special, index) => {
        data[`special_${index + 1}`] = special;
    });
    const fields = [
        ['physical_attack_growth', 'yuanshenAddPhysicalAttackGrowth'],
        ['magic_attack_growth', 'yuanshenAddMagicAttackGrowth'],
        ['physical_defense_growth', 'yuanshenAddPhysicalDefenseGrowth'],
        ['magic_defense_growth', 'yuanshenAddMagicDefenseGrowth'],
        ['attack_match_growth', 'yuanshenAddAttackMatchGrowth'],
        ['defense_match_growth', 'yuanshenAddDefenseMatchGrowth']
    ];
    fields.forEach(([key, id]) => {
        const val = document.getElementById(id).value;
        if (val) data[key] = val;
    });
    applyYuanshenExtraAttributesToData(data, 'add');
    try {
        const response = await fetch(`${YUANSHEN_API}/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (response.ok) {
            const result = await response.json();
            showMessage('yuanshenAddMessage', `成功录入: ${result.name} - ${formatPrice(result.price)}金币`, 'success');
            if (typeof saveYuanshenOptionsFromRecord === 'function') {
                saveYuanshenOptionsFromRecord(data);
            }
            document.getElementById('yuanshenAddForm').reset();
            clearYuanshenSkillPicker('yuanshenAddSkills', 'yuanshenAddSkillCount', 5);
            clearYuanshenSkillPicker('yuanshenAddSpecials', 'yuanshenAddSpecialCount', 3, '特技', '选择特技');
            resetYuanshenExtraRows('add');
            updateYuanshenPriceInputClass();
            refreshCustomSelects();
        } else {
            const error = await response.json();
            showMessage('yuanshenAddMessage', `录入失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('yuanshenAddMessage', `网络错误: ${error.message}`, 'error');
    }
});

document.getElementById('yuanshenSearchForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('yuanshenSearchName').value;
    const fusion = document.getElementById('yuanshenSearchFusion').value;
    const loading = document.getElementById('yuanshenSearchLoading');
    const resultDiv = document.getElementById('yuanshenSearchResult');
    loading.style.display = 'block';
    resultDiv.innerHTML = '';
    const params = new URLSearchParams();
    if (name) params.append('name', name);
    if (fusion) params.append('fusion', fusion);
    getSelectedYuanshenSkills('yuanshenSearchSkills').forEach(skill => {
        params.append('skill', skill);
    });
    getSelectedYuanshenSkills('yuanshenSearchSpecials').forEach(special => {
        params.append('special', special);
    });
    const fields = [
        ['physical_attack_growth', 'yuanshenSearchPhysicalAttackGrowth'],
        ['magic_attack_growth', 'yuanshenSearchMagicAttackGrowth'],
        ['physical_defense_growth', 'yuanshenSearchPhysicalDefenseGrowth'],
        ['magic_defense_growth', 'yuanshenSearchMagicDefenseGrowth'],
        ['attack_match_growth', 'yuanshenSearchAttackMatchGrowth'],
        ['defense_match_growth', 'yuanshenSearchDefenseMatchGrowth']
    ];
    fields.forEach(([key, id]) => {
        const val = document.getElementById(id).value;
        if (val) params.append(key, val);
    });
    appendYuanshenExtraParams(params);
    try {
        const response = await fetch(`${YUANSHEN_API}/search?${params.toString()}`);
        const data = await response.json();
        loading.style.display = 'none';
        if (response.ok) {
            if (data.length === 0) {
                resultDiv.innerHTML = '<div class="empty-state">未找到匹配的元神</div>';
            } else {
                let html = `
                    <table>
                        <thead>
                            <tr>
                                <th>元神名称</th>
                                <th>物攻成长</th>
                                <th>法攻成长</th>
                                <th>物防成长</th>
                                <th>法防成长</th>
                                <th>攻配成长</th>
                                <th>防配成长</th>
                                <th>技能</th>
                                <th>特技</th>
                                <th>融合</th>
                                <th>附加属性</th>
                                <th>价格</th>
                                <th>记录日期</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody>
                `;
                data.forEach(item => {
                    const skills = getYuanshenSkillList(item).join('，') || '-';
                    const specials = getYuanshenSpecialList(item).join('，') || '-';
                    const extraAttrParts = [];
                    appendYuanshenExtraAttrParts(extraAttrParts, item);
                    const extraAttrs = extraAttrParts.join('，') || '-';
                    const purchaseSummary = [
                        item.physical_attack_growth ? `物攻${item.physical_attack_growth}` : '',
                        item.magic_attack_growth ? `法攻${item.magic_attack_growth}` : '',
                        item.physical_defense_growth ? `物防${item.physical_defense_growth}` : '',
                        item.magic_defense_growth ? `法防${item.magic_defense_growth}` : '',
                        item.attack_match_growth ? `攻配${item.attack_match_growth}` : '',
                        item.defense_match_growth ? `防配${item.defense_match_growth}` : '',
                        skills !== '-' ? `技能：${skills}` : '',
                        specials !== '-' ? `特技：${specials}` : '',
                        hasDisplayValue(item.fusion) ? `融合：${item.fusion}` : '',
                        extraAttrs !== '-' ? `附加属性：${extraAttrs}` : ''
                    ].filter(Boolean).join('，');
                    html += `
                        <tr>
                            <td><strong>${displayValue(item.name)}</strong></td>
                            <td>${formatGrowthAttr(item.physical_attack_growth) || '-'}</td>
                            <td>${formatGrowthAttr(item.magic_attack_growth) || '-'}</td>
                            <td>${formatGrowthAttr(item.physical_defense_growth) || '-'}</td>
                                    <td>${formatGrowthAttr(item.magic_defense_growth) || '-'}</td>
                                    <td>${formatGrowthAttr(item.attack_match_growth) || '-'}</td>
                                    <td>${formatGrowthAttr(item.defense_match_growth) || '-'}</td>
                                    <td class="attr-text">${skills}</td>
                                    <td class="attr-text">${specials}</td>
                                    <td>${displayValue(item.fusion)}</td>
                                    <td class="attr-text">${extraAttrs}</td>
                            <td class="price-tag ${getPriceClass(item.price)}">${formatPrice(item.price)}</td>
                            <td>${displayValue(item.record_date)}</td>
                            <td>
                                ${purchaseButtonHtml('yuanshen', item.id, item.name, purchaseSummary, item.price)}
                                <button class="btn-danger" onclick="deleteYuanshen(${item.id}, this)">删除</button>
                            </td>
                        </tr>
                    `;
                });
                html += '</tbody></table>';
                resultDiv.innerHTML = html;
            }
        } else {
            resultDiv.innerHTML = `<div class="error">查询失败: ${data.detail || '未知错误'}</div>`;
        }
    } catch (error) {
        loading.style.display = 'none';
        resultDiv.innerHTML = `<div class="error">网络错误: ${error.message}</div>`;
    }
});

async function deleteYuanshen(id, button) {
    if (!await confirmAction('确定要删除这条元神价格记录吗？')) return;
    try {
        const response = await fetch(`${YUANSHEN_API}/${id}`, { method: 'DELETE' });
        if (response.ok) {
            const row = button.closest('tr');
            row.remove();
            showMessage('yuanshenSearchResult', '删除成功', 'success');
        } else {
            const error = await response.json();
            showMessage('yuanshenSearchResult', `删除失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('yuanshenSearchResult', `网络错误: ${error.message}`, 'error');
    }
}

// 初始化元神
setupYuanshenNameAutocomplete({
    inputId: 'yuanshenAddName',
    toggleId: 'yuanshenAddNameToggle',
    listId: 'yuanshenAddNameOptions'
});
setupYuanshenNameAutocomplete({
    inputId: 'yuanshenSearchName',
    toggleId: 'yuanshenSearchNameToggle',
    listId: 'yuanshenSearchNameOptions'
});
setupGrowthSelects();
setupYuanshenSkillPicker('yuanshenAddSkills', 'yuanshenAddSkillCount', 5);
setupYuanshenSkillPicker('yuanshenAddSpecials', 'yuanshenAddSpecialCount', 3, yuanshenSpecialOptions, '特技', '选择特技');
setupYuanshenSkillPicker('yuanshenSearchSkills', 'yuanshenSearchSkillCount');
setupYuanshenSkillPicker('yuanshenSearchSpecials', 'yuanshenSearchSpecialCount', null, yuanshenSpecialOptions, '特技', '选择特技');
setupYuanshenOcr();
ensureYuanshenExtraOptionSources();
resetYuanshenExtraRows('add');
resetYuanshenExtraRows('search');
document.getElementById('yuanshenAddExtraAttrRow').addEventListener('click', () => addYuanshenExtraRow('add'));
document.getElementById('yuanshenSearchExtraAttrRow').addEventListener('click', () => addYuanshenExtraRow('search'));
document.getElementById('saveYuanshenAddExtraOptions').addEventListener('click', () => saveYuanshenExtraOptions('add'));
document.getElementById('saveYuanshenSearchExtraOptions').addEventListener('click', () => saveYuanshenExtraOptions('search'));
enhanceAllCustomSelects();
updateYuanshenPriceInputClass();

document.addEventListener('click', event => {
    if (!event.target.closest('.autocomplete')) {
        hideYuanshenNameOptions('yuanshenAddNameOptions');
        hideYuanshenNameOptions('yuanshenSearchNameOptions');
    }
});
