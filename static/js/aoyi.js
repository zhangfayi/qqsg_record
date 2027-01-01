const AOYI_API = '/aoyi';

const aoyiNames = [
    '兵法二十四篇', '便宜十六策', '孙子兵法', '孙膑兵法', '墨子',
    '五禽戏', '孟德新书', '六韬', '山海经', '淮南子',
    '易经', '尚书', '青囊书', '神农本草经', '遁甲天书',
    '太平要术', '太玄经', '鬼谷遗文', '后羿射法', '射艺'
];

const aoyiSkillOptions = [
    '快斩之意', '千击万破', '灭器', '御魔之力', '凝神之力',
    '灼伤', '皮糙肉厚', '灭意凌云', '减反护体', '护体之神',
    '剑意凝神', '减暴护体', '以血还血', '痛击', '泥沼之力',
    '连环剑击', '万钧之压', '趋利避害', '血溅四野', '旋风三板斧',
    '剑气如铁', '借力回魂', '清心咒', '震慑夺魂', '精通阵法',
    '苍毒银箭', '衰弱诅咒', '濒死之护', '妙手之愈', '激箭决',
    '逃生', '凝风', '巧簧结球', '静神之意', '破意凝神',
    '噬血之术', '流风碎玉箭', '怒意之涛', '狂羽星箭阵'
];

const defaultAoyiNames = new Set(aoyiNames);

let aoyiOcrImageFile = null;
let aoyiOcrParsedFields = null;
let aoyiOcrPreviewUrl = '';

const aoyiOcrFieldLabels = {
    name: '奥义名称',
    talent_points: '天赋点',
    physical_damage: '物伤',
    magic_damage: '法伤',
    physical_defense: '物防',
    magic_defense: '法防',
    skill_1: '技能1',
    skill_2: '技能2',
    skill_3: '技能3',
    skill_4: '技能4',
    skill_5: '技能5',
    skill_6: '技能6',
    skill_7: '技能7',
    skill_8: '技能8',
    skill_9: '技能9',
    skill_10: '技能10',
    skill_11: '技能11',
    skill_12: '技能12',
    skill_13: '技能13',
    skill_14: '技能14',
    skill_15: '技能15'
};

const aoyiOcrHiddenKeys = new Set(
    Array.from({ length: 15 }, (_, index) => [`skill_${index + 1}_score`, `skill_${index + 1}_row`]).flat()
);

function fillAoyiSelect(selectId, values) {
    const select = document.getElementById(selectId);
    values.forEach(value => {
        const option = document.createElement('option');
        option.value = value;
        option.textContent = value;
        select.appendChild(option);
    });
}

function setupAoyiSelects() {
    fillAoyiSelect('aoyiAddName', aoyiNames);
    fillAoyiSelect('aoyiSearchName', aoyiNames);
}

function getSelectedAoyiSkills(containerId) {
    return Array.from(document.querySelectorAll(`#${containerId} input[type="checkbox"]:checked`))
        .map(input => input.value);
}

function updateAoyiSkillPickerState(containerId, countId, maxSkills = null) {
    const selected = getSelectedAoyiSkills(containerId);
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
    document.getElementById(countId).textContent = maxSkills === null
        ? `已选择 ${selected.length} 个技能`
        : `已选择 ${selected.length}/${maxSkills}`;
    toggle.textContent = selected.length > 0 ? selected.join('，') : '选择技能';
}

function clearAoyiSkillPicker(containerId, countId, maxSkills = null) {
    document.querySelectorAll(`#${containerId} input[type="checkbox"]`).forEach(input => {
        input.checked = false;
        input.disabled = false;
    });
    updateAoyiSkillPickerState(containerId, countId, maxSkills);
}

function setupAoyiSkillPicker(containerId, countId, maxSkills = null) {
    const container = document.getElementById(containerId);
    const group = container.closest('.skill-form-group');
    const panel = document.createElement('div');
    const toggle = document.createElement('button');

    toggle.type = 'button';
    toggle.className = 'skill-dropdown-toggle';
    toggle.textContent = '选择技能';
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
    aoyiSkillOptions.forEach(skill => {
        const label = document.createElement('label');
        label.className = 'skill-option';

        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.value = skill;
        checkbox.addEventListener('change', () => {
            updateAoyiSkillPickerState(containerId, countId, maxSkills);
        });

        const text = document.createElement('span');
        text.textContent = skill;

        label.appendChild(checkbox);
        label.appendChild(text);
        container.appendChild(label);
    });
    updateAoyiSkillPickerState(containerId, countId, maxSkills);
}

function getAoyiSkillList(item) {
    return Array.from({ length: 15 }, (_, index) => item[`skill_${index + 1}`]).filter(Boolean);
}

function updateAoyiPriceInputClass() {
    const input = document.getElementById('aoyiAddPrice');
    input.classList.remove(...priceClasses);
    if (input.value) {
        input.classList.add(getPriceClass(Number(input.value)));
    }
}

function limitAoyiPriceInput() {
    const input = document.getElementById('aoyiAddPrice');
    input.value = input.value.replace(/\D/g, '').slice(0, 11);
    if (Number(input.value) > MAX_PRICE) {
        input.value = String(MAX_PRICE);
    }
    updateAoyiPriceInputClass();
}

function normalizePercentInput(inputId) {
    const input = document.getElementById(inputId);
    if (input.value === '') return;
    const value = Number(input.value);
    if (value < 0) input.value = '0';
    if (value > 40) input.value = '40';
    if (value >= 0 && value <= 40) {
        input.value = String(Math.round(value * 100) / 100);
    }
}

function normalizeTalentInput(inputId) {
    const input = document.getElementById(inputId);
    if (input.value === '') return;
    const value = Number(input.value);
    if (value < 0) input.value = '0';
    if (value > 69) input.value = '69';
}

function readOptionalInt(inputId) {
    const value = document.getElementById(inputId).value;
    return value === '' ? null : parseInt(value);
}

function readOptionalFloat(inputId) {
    const value = document.getElementById(inputId).value;
    return value === '' ? null : parseFloat(value);
}

function escapeAoyiHtml(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    }[char]));
}

function setAoyiOcrImage(file) {
    if (!file || !file.type.startsWith('image/')) {
        showMessage('aoyiOcrMessage', '请上传或粘贴图片文件', 'error');
        return;
    }
    aoyiOcrImageFile = file;
    aoyiOcrParsedFields = null;
    document.getElementById('aoyiOcrApply').disabled = true;
    document.getElementById('aoyiOcrRawText').value = '';
    document.getElementById('aoyiOcrFields').innerHTML = '';
    if (aoyiOcrPreviewUrl) {
        URL.revokeObjectURL(aoyiOcrPreviewUrl);
    }
    aoyiOcrPreviewUrl = URL.createObjectURL(file);
    const preview = document.getElementById('aoyiOcrPreview');
    preview.src = aoyiOcrPreviewUrl;
    preview.style.display = 'block';
    document.getElementById('aoyiOcrPlaceholder').style.display = 'none';
}

function renderAoyiOcrFields(fields, warnings = []) {
    const fieldBox = document.getElementById('aoyiOcrFields');
    const chips = Object.entries(fields || {})
        .filter(([key]) => key !== 'ocr_note' && !aoyiOcrHiddenKeys.has(key))
        .map(([key, value]) => {
            const score = fields[`${key}_score`];
            const row = fields[`${key}_row`];
            const suffix = ['physical_damage', 'magic_damage', 'physical_defense', 'magic_defense'].includes(key)
                ? '%'
                : score
                    ? ` (${row || '技能行'} ${score})`
                    : '';
            return `<span class="equipment-ocr-chip">${aoyiOcrFieldLabels[key] || key}: ${escapeAoyiHtml(String(value))}${suffix}</span>`;
        });
    warnings.forEach(warning => {
        chips.push(`<span class="equipment-ocr-chip">${escapeAoyiHtml(warning)}</span>`);
    });
    if (fields?.ocr_note) {
        chips.push(`<span class="equipment-ocr-chip">${escapeAoyiHtml(fields.ocr_note)}</span>`);
    }
    fieldBox.innerHTML = chips.length ? chips.join('') : '<span class="equipment-ocr-chip">未识别到可填字段</span>';
}

function setAoyiSelectValue(id, value) {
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

function applyAoyiOcrFields() {
    if (!aoyiOcrParsedFields) return;
    const fields = aoyiOcrParsedFields;
    setAoyiSelectValue('aoyiAddName', fields.name);
    [
        ['aoyiAddTalentPoints', fields.talent_points],
        ['aoyiAddPhysicalDamage', fields.physical_damage],
        ['aoyiAddMagicDamage', fields.magic_damage],
        ['aoyiAddPhysicalDefense', fields.physical_defense],
        ['aoyiAddMagicDefense', fields.magic_defense]
    ].forEach(([id, value]) => {
        if (value !== undefined && value !== null && value !== '') {
            document.getElementById(id).value = value;
        }
    });
    const skills = Array.from({ length: 15 }, (_, index) => fields[`skill_${index + 1}`]).filter(Boolean);
    if (skills.length > 0) {
        document.querySelectorAll('#aoyiAddSkills input[type="checkbox"]').forEach(input => {
            input.checked = skills.includes(input.value);
        });
        updateAoyiSkillPickerState('aoyiAddSkills', 'aoyiAddSkillCount', 15);
    }
    refreshCustomSelects();
    showMessage('aoyiOcrMessage', '已填入表单，请核对后选择技能和填写价格', 'success');
}

async function recognizeAoyiOcrImage() {
    if (!aoyiOcrImageFile) {
        showMessage('aoyiOcrMessage', '请先选择或粘贴奥义截图', 'error');
        return;
    }
    const button = document.getElementById('aoyiOcrRun');
    button.disabled = true;
    button.textContent = '识别中...';
    const formData = new FormData();
    formData.append('image', aoyiOcrImageFile);
    const recognizeSkills = document.getElementById('aoyiOcrRecognizeSkills')?.checked === true;
    try {
        const response = await fetch(`${AOYI_API}/ocr?recognize_skills=${recognizeSkills ? 'true' : 'false'}`, {
            method: 'POST',
            body: formData
        });
        const result = await response.json();
        if (!response.ok) {
            showMessage('aoyiOcrMessage', `识别失败: ${result.detail || '未知错误'}`, 'error');
            return;
        }
        aoyiOcrParsedFields = result.fields || {};
        document.getElementById('aoyiOcrRawText').value = result.raw_text || '';
        renderAoyiOcrFields(aoyiOcrParsedFields, result.warnings || []);
        document.getElementById('aoyiOcrApply').disabled = Object.keys(aoyiOcrParsedFields)
            .filter(key => key !== 'ocr_note' && !aoyiOcrHiddenKeys.has(key)).length === 0;
        showMessage('aoyiOcrMessage', '识别完成，请核对后填入表单', 'success');
    } catch (error) {
        showMessage('aoyiOcrMessage', `网络错误: ${error.message}`, 'error');
    } finally {
        button.disabled = false;
        button.textContent = '识别截图';
    }
}

function setupAoyiOcr() {
    const fileInput = document.getElementById('aoyiOcrImage');
    if (!fileInput) return;
    fileInput.addEventListener('change', event => {
        setAoyiOcrImage(event.target.files[0]);
    });
    document.getElementById('aoyiOcrRun').addEventListener('click', recognizeAoyiOcrImage);
    document.getElementById('aoyiOcrApply').addEventListener('click', applyAoyiOcrFields);
    document.addEventListener('paste', event => {
        if (!document.getElementById('pageAoyi').classList.contains('active')) return;
        const imageItem = Array.from(event.clipboardData?.items || []).find(item => item.type.startsWith('image/'));
        if (!imageItem) return;
        setAoyiOcrImage(imageItem.getAsFile());
        showMessage('aoyiOcrMessage', '已读取粘贴截图，可以开始识别', 'success');
    });
}

document.getElementById('aoyiAddPrice').addEventListener('input', limitAoyiPriceInput);
['aoyiAddTalentPoints', 'aoyiSearchTalentPoints'].forEach(id => {
    document.getElementById(id).addEventListener('blur', () => normalizeTalentInput(id));
});
[
    'aoyiAddPhysicalDamage', 'aoyiAddMagicDamage', 'aoyiAddPhysicalDefense', 'aoyiAddMagicDefense',
    'aoyiSearchPhysicalDamage', 'aoyiSearchMagicDamage', 'aoyiSearchPhysicalDefense', 'aoyiSearchMagicDefense'
].forEach(id => {
    document.getElementById(id).addEventListener('blur', () => normalizePercentInput(id));
});

document.getElementById('aoyiAddForm').addEventListener('submit', async event => {
    event.preventDefault();
    normalizeTalentInput('aoyiAddTalentPoints');
    ['aoyiAddPhysicalDamage', 'aoyiAddMagicDamage', 'aoyiAddPhysicalDefense', 'aoyiAddMagicDefense'].forEach(normalizePercentInput);

    const selectedSkills = getSelectedAoyiSkills('aoyiAddSkills');
    if (selectedSkills.length === 0) {
        showMessage('aoyiAddMessage', '请至少选择1个奥义技能', 'error');
        return;
    }
    if (selectedSkills.length > 15) {
        showMessage('aoyiAddMessage', '奥义技能最多选择15个', 'error');
        return;
    }

    const data = {
        name: document.getElementById('aoyiAddName').value,
        talent_points: parseInt(document.getElementById('aoyiAddTalentPoints').value),
        price: parseFloat(document.getElementById('aoyiAddPrice').value)
    };
    [
        ['physical_damage', 'aoyiAddPhysicalDamage'],
        ['magic_damage', 'aoyiAddMagicDamage'],
        ['physical_defense', 'aoyiAddPhysicalDefense'],
        ['magic_defense', 'aoyiAddMagicDefense']
    ].forEach(([key, id]) => {
        const value = readOptionalFloat(id);
        if (value !== null) data[key] = value;
    });
    selectedSkills.forEach((skill, index) => {
        data[`skill_${index + 1}`] = skill;
    });
    if (data.price > MAX_PRICE) {
        showMessage('aoyiAddMessage', '价格不能超过100亿', 'error');
        return;
    }

    try {
        const response = await fetch(`${AOYI_API}/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (response.ok) {
            const result = await response.json();
            showMessage('aoyiAddMessage', `成功录入: ${result.name} - ${formatPrice(result.price)}金币`, 'success');
            if (typeof saveAoyiOptionsFromRecord === 'function') {
                saveAoyiOptionsFromRecord(data);
            }
            document.getElementById('aoyiAddForm').reset();
            clearAoyiSkillPicker('aoyiAddSkills', 'aoyiAddSkillCount', 15);
            updateAoyiPriceInputClass();
            refreshCustomSelects();
        } else {
            const error = await response.json();
            showMessage('aoyiAddMessage', `录入失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('aoyiAddMessage', `网络错误: ${error.message}`, 'error');
    }
});

document.getElementById('aoyiSearchForm').addEventListener('submit', async event => {
    event.preventDefault();
    normalizeTalentInput('aoyiSearchTalentPoints');
    ['aoyiSearchPhysicalDamage', 'aoyiSearchMagicDamage', 'aoyiSearchPhysicalDefense', 'aoyiSearchMagicDefense'].forEach(normalizePercentInput);

    const params = new URLSearchParams();
    const name = document.getElementById('aoyiSearchName').value;
    if (name) params.append('name', name);
    [
        ['talent_points', 'aoyiSearchTalentPoints'],
        ['physical_damage', 'aoyiSearchPhysicalDamage'],
        ['magic_damage', 'aoyiSearchMagicDamage'],
        ['physical_defense', 'aoyiSearchPhysicalDefense'],
        ['magic_defense', 'aoyiSearchMagicDefense']
    ].forEach(([key, id]) => {
        const value = document.getElementById(id).value;
        if (value !== '') params.append(key, value);
    });
    getSelectedAoyiSkills('aoyiSearchSkills').forEach(skill => {
        params.append('skill', skill);
    });

    const loading = document.getElementById('aoyiSearchLoading');
    const resultDiv = document.getElementById('aoyiSearchResult');
    loading.style.display = 'block';
    resultDiv.innerHTML = '';

    try {
        const response = await fetch(`${AOYI_API}/search?${params.toString()}`);
        const data = await response.json();
        loading.style.display = 'none';
        if (!response.ok) {
            resultDiv.innerHTML = `<div class="error">查询失败: ${data.detail || '未知错误'}</div>`;
            return;
        }
        if (data.length === 0) {
            resultDiv.innerHTML = '<div class="empty-state">未找到匹配的奥义</div>';
            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>奥义名称</th>
                        <th>天赋点</th>
                        <th>属性</th>
                        <th>技能</th>
                        <th>价格</th>
                        <th>记录日期</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
        `;
        data.forEach(item => {
            const attrs = [
                hasDisplayValue(item.physical_damage) ? `物伤${hasDisplayValue(item.physical_damage_aptitude) ? `${item.physical_damage_aptitude}/` : ''}${item.physical_damage}%` : '',
                hasDisplayValue(item.magic_damage) ? `法伤${hasDisplayValue(item.magic_damage_aptitude) ? `${item.magic_damage_aptitude}/` : ''}${item.magic_damage}%` : '',
                hasDisplayValue(item.physical_defense) ? `物防${hasDisplayValue(item.physical_defense_aptitude) ? `${item.physical_defense_aptitude}/` : ''}${item.physical_defense}%` : '',
                hasDisplayValue(item.magic_defense) ? `法防${hasDisplayValue(item.magic_defense_aptitude) ? `${item.magic_defense_aptitude}/` : ''}${item.magic_defense}%` : '',
                hasDisplayValue(item.talent_value) ? `天赋${item.talent_value}` : '',
                hasDisplayValue(item.level) ? `${item.level}级` : '',
                item.color ? item.color : '',
                item.experience ? `经验${item.experience}` : ''
            ].filter(Boolean).join('，') || '-';
            const skills = getAoyiSkillList(item).join('，') || '-';
            const purchaseSummary = [
                hasDisplayValue(item.talent_points) ? `天赋点：${item.talent_points}` : '',
                attrs !== '-' ? attrs : '',
                skills !== '-' ? `技能：${skills}` : ''
            ].filter(Boolean).join('，');
            html += `
                <tr>
                    <td><strong>${displayValue(item.name)}</strong></td>
                    <td>${displayValue(item.talent_points)}</td>
                    <td class="attr-text">${attrs}</td>
                    <td class="attr-text">${skills}</td>
                    <td class="price-tag ${getPriceClass(item.price)}">${formatPrice(item.price)}</td>
                    <td>${displayValue(item.record_date)}</td>
                    <td>
                        ${purchaseButtonHtml('aoyi', item.id, item.name, purchaseSummary, item.price)}
                        <button class="btn-danger" onclick="deleteAoyi(${item.id}, this)">删除</button>
                    </td>
                </tr>
            `;
        });
        html += '</tbody></table>';
        resultDiv.innerHTML = html;
    } catch (error) {
        loading.style.display = 'none';
        resultDiv.innerHTML = `<div class="error">网络错误: ${error.message}</div>`;
    }
});

async function deleteAoyi(id, button) {
    if (!await confirmAction('确定要删除这条奥义价格记录吗？')) return;
    try {
        const response = await fetch(`${AOYI_API}/${id}`, { method: 'DELETE' });
        if (response.ok) {
            button.closest('tr').remove();
            showMessage('aoyiSearchResult', '删除成功', 'success');
        } else {
            const error = await response.json();
            showMessage('aoyiSearchResult', `删除失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('aoyiSearchResult', `网络错误: ${error.message}`, 'error');
    }
}

document.addEventListener('click', event => {
    if (!event.target.closest('.skill-form-group')) {
        document.querySelectorAll('.skill-form-group.open').forEach(group => {
            group.classList.remove('open');
        });
    }
});

setupAoyiSelects();
setupAoyiSkillPicker('aoyiAddSkills', 'aoyiAddSkillCount', 15);
setupAoyiSkillPicker('aoyiSearchSkills', 'aoyiSearchSkillCount');
setupAoyiOcr();
enhanceAllCustomSelects();
updateAoyiPriceInputClass();
