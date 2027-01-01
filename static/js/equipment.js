let equipmentCatalog = [];
let equipmentByName = new Map();
let equipmentNames = [];
let defaultEquipmentNames = new Set();
let equipmentExtraRowSeq = 0;
const weaponAttributeOptions = {
    attack: Array.from({ length: 12 }, (_, index) => 18 + index * 6),
    magicAttack: Array.from({ length: 12 }, (_, index) => 18 + index * 6),
    strength: Array.from({ length: 11 }, (_, index) => 3 + index),
    crit: Array.from({ length: 4 }, (_, index) => 1 + index),
    speed: Array.from({ length: 5 }, (_, index) => 2 + index),
    damageBonus: Array.from({ length: 21 }, (_, index) => 20 + index),
    remodelAttrs: ['月蚀', '纳术', '窒息', '刮骨', '致命'],
    remodelAttrLevel: Array.from({ length: 7 }, (_, index) => 3 + index),
    fourSymbol: Array.from({ length: 6 }, (_, index) => 3 + index),
    topMagicDefense: Array.from({ length: 14 }, (_, index) => 18 + index * 6),
    topPhysicalDefense: Array.from({ length: 14 }, (_, index) => 18 + index * 6),
    topGuardResistLevel: Array.from({ length: 5 }, (_, index) => 2 + index),
    topDefenseBonus: Array.from({ length: 7 }, (_, index) => 8 + index),
    topRemodelAttrLevel: Array.from({ length: 7 }, (_, index) => 3 + index),
    topFourSymbol: Array.from({ length: 6 }, (_, index) => 3 + index),
    helmetDefense: Array.from({ length: 14 }, (_, index) => 12 + index * 6),
    helmetConstitution: Array.from({ length: 13 }, (_, index) => 2 + index),
    helmetRemodelAttrs: ['眩晕', '恐惧'],
    helmetLevel: Array.from({ length: 7 }, (_, index) => 3 + index),
    gloveStrength: Array.from({ length: 13 }, (_, index) => 2 + index),
    gloveSpeedResistLevel: Array.from({ length: 5 }, (_, index) => 2 + index),
    gloveDamageBonus: Array.from({ length: 7 }, (_, index) => 8 + index),
    gloveLevel: Array.from({ length: 7 }, (_, index) => 3 + index),
    bottomDefense: Array.from({ length: 15 }, (_, index) => 12 + index * 6),
    bottomConstitution: Array.from({ length: 13 }, (_, index) => 2 + index),
    bottomFairySpellLevel: Array.from({ length: 7 }, (_, index) => 3 + index),
    shoeEvasion: Array.from({ length: 14 }, (_, index) => 8 + index),
    shoeRemodelAttrs: ['僵直', '缚足'],
    shoeLevel: Array.from({ length: 7 }, (_, index) => 3 + index),
    accessoryStrength: Array.from({ length: 9 }, (_, index) => 4 + index)
};

const equipmentExtraAttributeFields = [
    { field: 'enhance_level', addId: 'addEnhanceLevel', searchId: 'searchEnhanceLevel', label: '强化', type: 'int' },
    { field: 'open_holes', addId: 'addOpenHoles', searchId: 'searchOpenHoles', label: '开孔', type: 'int' },
    { field: 'hole_status', addId: 'addHoleStatus', searchId: 'searchHoleStatus', label: '孔状态', type: 'text' },
    { field: 'prestige', addId: 'addPrestige', searchId: 'searchPrestige', label: '声望', type: 'int' },
    { field: 'old_prestige', addId: 'addOldPrestige', searchId: 'searchOldPrestige', label: '旧声望', type: 'int' },
    { field: 'inlay', addId: 'addInlay', searchId: 'searchInlay', label: '镶嵌', type: 'text' },
    { field: 'creator', addId: 'addCreator', searchId: 'searchCreator', label: '铸造者', type: 'text' },
    { field: 'life', addId: 'addLife', searchId: 'searchLife', label: '生命', type: 'int' },
    { field: 'skill_attr_name', addId: 'addSkillAttrName', searchId: 'searchSkillAttrName', label: '技能属性名', type: 'text' },
    { field: 'skill_attr_level', addId: 'addSkillAttrLevel', searchId: 'searchSkillAttrLevel', label: '技能等级', type: 'int' },
    { field: 'riyue_skill_level', addId: 'addRiyueSkillLevel', searchId: 'searchRiyueSkillLevel', label: '日月如箭', type: 'int' },
    { field: 'base_hit', addId: 'addBaseHit', searchId: 'searchBaseHit', label: '命中', type: 'int' },
    { field: 'intelligence', addId: 'addIntelligence', searchId: 'searchIntelligence', label: '智力', type: 'int' },
    { field: 'yao_resist_level', addId: 'addYaoResistLevel', searchId: 'searchYaoResistLevel', label: '妖法抗性等级', type: 'int' },
    { field: 'stamina', addId: 'addStamina', searchId: 'searchStamina', label: '体力', type: 'int' },
    { field: 'agility', addId: 'addAgility', searchId: 'searchAgility', label: '灵活', type: 'int' },
    { field: 'blood_bonus', addId: 'addBloodBonus', searchId: 'searchBloodBonus', label: '血气增加', type: 'int' },
    { field: 'xuanli_bonus', addId: 'addXuanliBonus', searchId: 'searchXuanliBonus', label: '玄力增加', type: 'int' },
    { field: 'remodel_hit', addId: 'addRemodelHit', searchId: 'searchRemodelHit', label: '改造命中', type: 'int' },
    { field: 'ningshen_level', addId: 'addNingshenLevel', searchId: 'searchNingshenLevel', label: '宁神', type: 'int' }
];

function fillAttributeSelect(selectId, values) {
    const select = document.getElementById(selectId);
    select.dataset.valuePrefix = '+';
    values.forEach(value => {
        const option = document.createElement('option');
        option.value = value;
        option.textContent = `+${value}`;
        select.appendChild(option);
    });
}

function fillTextSelect(selectId, values) {
    const select = document.getElementById(selectId);
    values.forEach(value => {
        const option = document.createElement('option');
        option.value = value;
        option.textContent = value;
        select.appendChild(option);
    });
}

function setupAttributeSelects() {
    fillAttributeSelect('addAttack', weaponAttributeOptions.attack);
    fillAttributeSelect('searchAttack', weaponAttributeOptions.attack);
    fillAttributeSelect('addMagicAttack', weaponAttributeOptions.magicAttack);
    fillAttributeSelect('searchMagicAttack', weaponAttributeOptions.magicAttack);
    fillAttributeSelect('addStrength', weaponAttributeOptions.strength);
    fillAttributeSelect('searchStrength', weaponAttributeOptions.strength);
    fillAttributeSelect('addCrit', weaponAttributeOptions.crit);
    fillAttributeSelect('searchCrit', weaponAttributeOptions.crit);
    fillAttributeSelect('addSpeed', weaponAttributeOptions.speed);
    fillAttributeSelect('searchSpeed', weaponAttributeOptions.speed);
    fillAttributeSelect('addDamageBonus', weaponAttributeOptions.damageBonus);
    fillAttributeSelect('searchDamageBonus', weaponAttributeOptions.damageBonus);
    fillTextSelect('addRemodelAttr', weaponAttributeOptions.remodelAttrs);
    fillTextSelect('searchRemodelAttr', weaponAttributeOptions.remodelAttrs);
    fillAttributeSelect('addRemodelAttrLevel', weaponAttributeOptions.remodelAttrLevel);
    fillAttributeSelect('searchRemodelAttrLevel', weaponAttributeOptions.remodelAttrLevel);
    fillAttributeSelect('addFourDamage', weaponAttributeOptions.fourSymbol);
    fillAttributeSelect('searchFourDamage', weaponAttributeOptions.fourSymbol);
    fillAttributeSelect('addTopMagicDefense', weaponAttributeOptions.topMagicDefense);
    fillAttributeSelect('searchTopMagicDefense', weaponAttributeOptions.topMagicDefense);
    fillAttributeSelect('addTopPhysicalDefense', weaponAttributeOptions.topPhysicalDefense);
    fillAttributeSelect('searchTopPhysicalDefense', weaponAttributeOptions.topPhysicalDefense);
    fillAttributeSelect('addTopGuardResistLevel', weaponAttributeOptions.topGuardResistLevel);
    fillAttributeSelect('searchTopGuardResistLevel', weaponAttributeOptions.topGuardResistLevel);
    fillAttributeSelect('addTopPhysicalDefenseBonus', weaponAttributeOptions.topDefenseBonus);
    fillAttributeSelect('searchTopPhysicalDefenseBonus', weaponAttributeOptions.topDefenseBonus);
    fillAttributeSelect('addTopMagicDefenseBonus', weaponAttributeOptions.topDefenseBonus);
    fillAttributeSelect('searchTopMagicDefenseBonus', weaponAttributeOptions.topDefenseBonus);
    fillAttributeSelect('addTopRemodelAttrLevel', weaponAttributeOptions.topRemodelAttrLevel);
    fillAttributeSelect('searchTopRemodelAttrLevel', weaponAttributeOptions.topRemodelAttrLevel);
    fillAttributeSelect('addTopFourSymbol', weaponAttributeOptions.topFourSymbol);
    fillAttributeSelect('searchTopFourSymbol', weaponAttributeOptions.topFourSymbol);
    fillAttributeSelect('addHelmetPhysicalDefense', weaponAttributeOptions.helmetDefense);
    fillAttributeSelect('searchHelmetPhysicalDefense', weaponAttributeOptions.helmetDefense);
    fillAttributeSelect('addHelmetMagicDefense', weaponAttributeOptions.helmetDefense);
    fillAttributeSelect('searchHelmetMagicDefense', weaponAttributeOptions.helmetDefense);
    fillAttributeSelect('addHelmetConstitution', weaponAttributeOptions.helmetConstitution);
    fillAttributeSelect('searchHelmetConstitution', weaponAttributeOptions.helmetConstitution);
    fillAttributeSelect('addHelmetPhysicalDefenseBonus', weaponAttributeOptions.topDefenseBonus);
    fillAttributeSelect('searchHelmetPhysicalDefenseBonus', weaponAttributeOptions.topDefenseBonus);
    fillAttributeSelect('addHelmetMagicDefenseBonus', weaponAttributeOptions.topDefenseBonus);
    fillAttributeSelect('searchHelmetMagicDefenseBonus', weaponAttributeOptions.topDefenseBonus);
    fillTextSelect('addHelmetRemodelAttr', weaponAttributeOptions.helmetRemodelAttrs);
    fillTextSelect('searchHelmetRemodelAttr', weaponAttributeOptions.helmetRemodelAttrs);
    fillAttributeSelect('addHelmetRemodelAttrLevel', weaponAttributeOptions.helmetLevel);
    fillAttributeSelect('searchHelmetRemodelAttrLevel', weaponAttributeOptions.helmetLevel);
    fillAttributeSelect('addHelmetFourSymbol', weaponAttributeOptions.fourSymbol);
    fillAttributeSelect('searchHelmetFourSymbol', weaponAttributeOptions.fourSymbol);
    fillAttributeSelect('addGloveStrength', weaponAttributeOptions.gloveStrength);
    fillAttributeSelect('searchGloveStrength', weaponAttributeOptions.gloveStrength);
    fillAttributeSelect('addGloveSpeedResistLevel', weaponAttributeOptions.gloveSpeedResistLevel);
    fillAttributeSelect('searchGloveSpeedResistLevel', weaponAttributeOptions.gloveSpeedResistLevel);
    fillAttributeSelect('addGloveDamageBonus', weaponAttributeOptions.gloveDamageBonus);
    fillAttributeSelect('searchGloveDamageBonus', weaponAttributeOptions.gloveDamageBonus);
    fillAttributeSelect('addGloveCritDamageLevel', weaponAttributeOptions.gloveLevel);
    fillAttributeSelect('searchGloveCritDamageLevel', weaponAttributeOptions.gloveLevel);
    fillAttributeSelect('addGloveFourSymbol', weaponAttributeOptions.fourSymbol);
    fillAttributeSelect('searchGloveFourSymbol', weaponAttributeOptions.fourSymbol);
    fillAttributeSelect('addBottomPhysicalDefense', weaponAttributeOptions.bottomDefense);
    fillAttributeSelect('searchBottomPhysicalDefense', weaponAttributeOptions.bottomDefense);
    fillAttributeSelect('addBottomMagicDefense', weaponAttributeOptions.bottomDefense);
    fillAttributeSelect('searchBottomMagicDefense', weaponAttributeOptions.bottomDefense);
    fillAttributeSelect('addBottomConstitution', weaponAttributeOptions.bottomConstitution);
    fillAttributeSelect('searchBottomConstitution', weaponAttributeOptions.bottomConstitution);
    fillAttributeSelect('addBottomPhysicalDefenseBonus', weaponAttributeOptions.topDefenseBonus);
    fillAttributeSelect('searchBottomPhysicalDefenseBonus', weaponAttributeOptions.topDefenseBonus);
    fillAttributeSelect('addBottomMagicDefenseBonus', weaponAttributeOptions.topDefenseBonus);
    fillAttributeSelect('searchBottomMagicDefenseBonus', weaponAttributeOptions.topDefenseBonus);
    fillAttributeSelect('addBottomFairySpellLevel', weaponAttributeOptions.bottomFairySpellLevel);
    fillAttributeSelect('searchBottomFairySpellLevel', weaponAttributeOptions.bottomFairySpellLevel);
    fillAttributeSelect('addBottomFourSymbol', weaponAttributeOptions.fourSymbol);
    fillAttributeSelect('searchBottomFourSymbol', weaponAttributeOptions.fourSymbol);
    fillAttributeSelect('addShoeEvasion', weaponAttributeOptions.shoeEvasion);
    fillAttributeSelect('searchShoeEvasion', weaponAttributeOptions.shoeEvasion);
    fillTextSelect('addShoeRemodelAttr', weaponAttributeOptions.shoeRemodelAttrs);
    fillTextSelect('searchShoeRemodelAttr', weaponAttributeOptions.shoeRemodelAttrs);
    fillAttributeSelect('addShoeBindLevel', weaponAttributeOptions.shoeLevel);
    fillAttributeSelect('searchShoeBindLevel', weaponAttributeOptions.shoeLevel);
    fillAttributeSelect('addShoeFourSymbol', weaponAttributeOptions.fourSymbol);
    fillAttributeSelect('searchShoeFourSymbol', weaponAttributeOptions.fourSymbol);
    fillAttributeSelect('addAccessoryStrength', weaponAttributeOptions.accessoryStrength);
    fillAttributeSelect('searchAccessoryStrength', weaponAttributeOptions.accessoryStrength);
}

function parseEquipmentExtraValue(fieldConfig, rawValue) {
    if (!rawValue) return null;
    if (fieldConfig.type === 'int') {
        const value = parseInt(rawValue, 10);
        return Number.isNaN(value) ? null : value;
    }
    return rawValue;
}

function getEquipmentExtraContainer(mode) {
    return document.getElementById(mode === 'add' ? 'addExtraAttrs' : 'searchExtraAttrs');
}

function getEquipmentExtraSourceSelect(fieldConfig, mode) {
    return document.getElementById(mode === 'add' ? fieldConfig.addId : fieldConfig.searchId);
}

function getEquipmentExtraRowValues(mode) {
    return Array.from(getEquipmentExtraContainer(mode).querySelectorAll('.equipment-extra-row'))
        .map(row => {
            const fieldName = row.querySelector('.equipment-extra-field')?.value;
            const fieldConfig = equipmentExtraAttributeFields.find(item => item.field === fieldName);
            const rawValue = row.querySelector('.equipment-extra-value')?.value.trim();
            if (!fieldConfig || !rawValue) {
                return null;
            }
            const value = parseEquipmentExtraValue(fieldConfig, rawValue);
            return value === null ? null : { fieldConfig, value };
        })
        .filter(Boolean);
}

function applyEquipmentExtraAttributesToData(data, mode) {
    getEquipmentExtraRowValues(mode).forEach(({ fieldConfig, value }) => {
        data[fieldConfig.field] = value;
    });
}

function appendEquipmentExtraParams(params) {
    getEquipmentExtraRowValues('search').forEach(({ fieldConfig, value }) => {
        params.append(fieldConfig.field, value);
    });
}

function appendEquipmentExtraAttrParts(attrParts, item) {
    equipmentExtraAttributeFields.forEach(fieldConfig => {
        const value = item[fieldConfig.field];
        if (value === null || value === undefined || value === '') {
            return;
        }
        attrParts.push(`${fieldConfig.label}${fieldConfig.type === 'int' ? '+' : '：'}${value}`);
    });
}

function appendEquipmentRawAttrParts(attrParts, item) {
    if (item.raw_basic_attrs) {
        attrParts.push(`基础属性：${escapeEquipmentHtml(item.raw_basic_attrs)}`);
    }
    if (item.raw_remodel_attrs) {
        attrParts.push(`改造属性：${escapeEquipmentHtml(item.raw_remodel_attrs)}`);
    }
    if (item.raw_main_attr) {
        attrParts.push(`改造主属性：${escapeEquipmentHtml(item.raw_main_attr)}`);
    }
}

async function saveEquipmentExtraOptions(mode) {
    if (typeof saveOptionItems !== 'function') {
        showMessage(mode === 'add' ? 'addMessage' : 'searchResult', '选项功能还没加载完成，请稍后再试', 'error');
        return;
    }
    const items = getEquipmentExtraRowValues(mode)
        .map(({ fieldConfig, value }) => ({
            module: 'equipment',
            field: fieldConfig.field,
            value: String(value)
        }));

    const messageId = mode === 'add' ? 'addMessage' : 'searchResult';
    if (items.length === 0) {
        showMessage(messageId, '请先填写至少一个附加属性选项', 'error');
        return;
    }
    await saveOptionItems(items);
    refreshEquipmentExtraRows(mode);
    showMessage(messageId, '附加属性选项已保存，下次可以从下拉框选择', 'success');
}

function createEquipmentExtraFieldSelect(mode, selectedField = '') {
    const select = document.createElement('select');
    select.className = 'equipment-extra-field';
    select.id = `${mode}ExtraField${equipmentExtraRowSeq}`;
    select.innerHTML = `<option value="">${mode === 'add' ? '选择属性' : '全部属性'}</option>`;
    equipmentExtraAttributeFields.forEach(fieldConfig => {
        const option = document.createElement('option');
        option.value = fieldConfig.field;
        option.textContent = fieldConfig.label;
        select.appendChild(option);
    });
    select.value = selectedField;
    return select;
}

function createEquipmentExtraValueSelect(mode, fieldConfig, selectedValue = '') {
    const select = document.createElement('select');
    select.className = 'equipment-extra-value';
    select.id = `${mode}ExtraValue${equipmentExtraRowSeq}`;
    if (!fieldConfig) {
        select.innerHTML = '<option value="">先选择属性</option>';
        select.disabled = true;
        return select;
    }
    const sourceSelect = getEquipmentExtraSourceSelect(fieldConfig, mode);
    Array.from(sourceSelect?.options || []).forEach(sourceOption => {
        const option = document.createElement('option');
        option.value = sourceOption.value;
        option.textContent = sourceOption.textContent;
        select.appendChild(option);
    });
    select.value = String(selectedValue ?? '');
    return select;
}

function renderEquipmentExtraValueSelect(row, mode, selectedValue = '') {
    const fieldName = row.querySelector('.equipment-extra-field')?.value;
    const fieldConfig = equipmentExtraAttributeFields.find(item => item.field === fieldName);
    const valueGroup = row.querySelector('.equipment-extra-value-group');
    valueGroup.innerHTML = '<label>属性值</label>';
    const valueSelect = createEquipmentExtraValueSelect(mode, fieldConfig, selectedValue);
    valueGroup.appendChild(valueSelect);
    if (typeof enhanceCustomSelect === 'function') {
        enhanceCustomSelect(valueSelect);
    }
    if (selectedValue !== '' && fieldConfig && typeof setSelectCustomValue === 'function') {
        setSelectCustomValue(valueSelect, String(selectedValue));
        refreshCustomSelect(valueSelect);
    }
}

function addEquipmentExtraRow(mode, selectedField = '', selectedValue = '') {
    const container = getEquipmentExtraContainer(mode);
    const row = document.createElement('div');
    row.className = 'equipment-extra-row';

    const fieldGroup = document.createElement('div');
    fieldGroup.className = 'form-group';
    fieldGroup.innerHTML = '<label>属性名</label>';
    const fieldSelect = createEquipmentExtraFieldSelect(mode, selectedField);
    fieldGroup.appendChild(fieldSelect);

    const valueGroup = document.createElement('div');
    valueGroup.className = 'form-group equipment-extra-value-group';

    const removeButton = document.createElement('button');
    removeButton.type = 'button';
    removeButton.className = 'btn-danger equipment-extra-remove';
    removeButton.textContent = '删除';
    removeButton.addEventListener('click', () => {
        row.remove();
        if (container.querySelectorAll('.equipment-extra-row').length === 0) {
            addEquipmentExtraRow(mode);
        }
    });

    row.appendChild(fieldGroup);
    row.appendChild(valueGroup);
    row.appendChild(removeButton);
    container.appendChild(row);
    equipmentExtraRowSeq += 1;

    if (typeof enhanceCustomSelect === 'function') {
        enhanceCustomSelect(fieldSelect);
    }
    fieldSelect.addEventListener('change', () => renderEquipmentExtraValueSelect(row, mode));
    renderEquipmentExtraValueSelect(row, mode, selectedValue);
}

function resetEquipmentExtraRows(mode) {
    getEquipmentExtraContainer(mode).innerHTML = '';
    addEquipmentExtraRow(mode);
}

function setEquipmentExtraRowsFromFields(fields) {
    const filledFields = equipmentExtraAttributeFields
        .map(fieldConfig => ({ fieldConfig, value: fields[fieldConfig.field] }))
        .filter(({ value }) => value !== undefined && value !== null && value !== '');
    getEquipmentExtraContainer('add').innerHTML = '';
    if (filledFields.length === 0) {
        addEquipmentExtraRow('add');
        return;
    }
    filledFields.forEach(({ fieldConfig, value }) => {
        addEquipmentExtraRow('add', fieldConfig.field, value);
    });
}

function refreshEquipmentExtraRows(mode) {
    getEquipmentExtraContainer(mode).querySelectorAll('.equipment-extra-row').forEach(row => {
        const currentValue = row.querySelector('.equipment-extra-value')?.value || '';
        renderEquipmentExtraValueSelect(row, mode, currentValue);
    });
}

function updateWeaponAttrVisibility(partSelectId, attrContainerId, requiredSelectId = null) {
    const isWeapon = document.getElementById(partSelectId).value === '武器';
    const container = document.getElementById(attrContainerId);
    container.style.display = isWeapon ? 'grid' : 'none';
    if (requiredSelectId) {
        document.getElementById(requiredSelectId).required = isWeapon;
    }

    if (!isWeapon) {
        container.querySelectorAll('select').forEach(select => {
            select.value = '';
        });
    }
}

function updateTopAttrVisibility(partSelectId, attrContainerId) {
    const isTop = document.getElementById(partSelectId).value === '上装';
    const container = document.getElementById(attrContainerId);
    container.style.display = isTop ? 'grid' : 'none';

    if (!isTop) {
        container.querySelectorAll('select').forEach(select => {
            select.value = '';
        });
    }
}

function updateHelmetAttrVisibility(partSelectId, attrContainerId) {
    const isHelmet = document.getElementById(partSelectId).value === '头部';
    const container = document.getElementById(attrContainerId);
    container.style.display = isHelmet ? 'grid' : 'none';

    if (!isHelmet) {
        container.querySelectorAll('select').forEach(select => {
            select.value = '';
        });
    }
}

function updateGloveAttrVisibility(partSelectId, attrContainerId) {
    const isGlove = document.getElementById(partSelectId).value === '手套';
    const container = document.getElementById(attrContainerId);
    container.style.display = isGlove ? 'grid' : 'none';

    if (!isGlove) {
        container.querySelectorAll('select').forEach(select => {
            select.value = '';
        });
    }
}

function updateBottomAttrVisibility(partSelectId, attrContainerId) {
    const isBottom = document.getElementById(partSelectId).value === '下装';
    const container = document.getElementById(attrContainerId);
    container.style.display = isBottom ? 'grid' : 'none';

    if (!isBottom) {
        container.querySelectorAll('select').forEach(select => {
            select.value = '';
        });
    }
}

function updateShoeAttrVisibility(partSelectId, attrContainerId) {
    const isShoe = document.getElementById(partSelectId).value === '鞋子';
    const container = document.getElementById(attrContainerId);
    container.style.display = isShoe ? 'grid' : 'none';

    if (!isShoe) {
        container.querySelectorAll('select, input').forEach(field => {
            field.value = '';
        });
    }
}

function updateMaskAttrVisibility(partSelectId, attrContainerId) {
    const isMask = document.getElementById(partSelectId).value === '面具';
    const container = document.getElementById(attrContainerId);
    container.style.display = isMask ? 'grid' : 'none';

    if (!isMask) {
        container.querySelectorAll('select').forEach(select => {
            select.value = '';
        });
    }
}

function updateAccessoryAttrVisibility(partSelectId, attrContainerId) {
    const isAccessory = document.getElementById(partSelectId).value === '首饰';
    const container = document.getElementById(attrContainerId);
    container.style.display = isAccessory ? 'grid' : 'none';

    if (!isAccessory) {
        container.querySelectorAll('select').forEach(select => {
            select.value = '';
        });
    }
}

function updateWingAttrVisibility(partSelectId, attrContainerId) {
    const isWing = document.getElementById(partSelectId).value === '翅膀';
    const container = document.getElementById(attrContainerId);
    container.style.display = isWing ? 'grid' : 'none';

    if (!isWing) {
        container.querySelectorAll('select').forEach(select => {
            select.value = '';
        });
    }
}

function updateTalismanAttrVisibility(partSelectId, attrContainerId) {
    const isTalisman = document.getElementById(partSelectId).value === '符咒';
    const container = document.getElementById(attrContainerId);
    container.style.display = isTalisman ? 'grid' : 'none';

    if (!isTalisman) {
        container.querySelectorAll('select').forEach(select => {
            select.value = '';
        });
    }
}

function setFieldVisible(selectId, visible) {
    const select = document.getElementById(selectId);
    select.closest('.form-group').style.display = visible ? 'block' : 'none';
    if (!visible) {
        select.value = '';
    }
}

function updateJobSpecificDefenseFields(mode) {
    const prefix = mode === 'add' ? 'add' : 'search';
    const job = document.getElementById(`${prefix}Job`).value;
    const part = document.getElementById(`${prefix}Part`).value;

    const topIsActive = part === '上装';
    setFieldVisible(`${prefix}TopMagicDefense`, topIsActive);
    setFieldVisible(`${prefix}TopPhysicalDefense`, topIsActive);

    const helmetIsActive = part === '头部';
    setFieldVisible(`${prefix}HelmetPhysicalDefense`, helmetIsActive);
    setFieldVisible(`${prefix}HelmetMagicDefense`, helmetIsActive);
}

function updatePartAttrVisibility(mode) {
    const isAdd = mode === 'add';
    const partSelectId = isAdd ? 'addPart' : 'searchPart';
    const part = document.getElementById(partSelectId).value;
    const isMask = part === '面具';
    const isAccessory = part === '首饰';
    const isWing = part === '翅膀';
    const isTalisman = part === '符咒';
    const isSpecialPart = isMask || isAccessory || isWing || isTalisman;
    const isNoQuality = isWing || isTalisman;

    // 面具/首饰/翅膀/符咒时职业和等级非必填
    const jobSelectId = isAdd ? 'addJob' : 'searchJob';
    document.getElementById(jobSelectId).required = isAdd && !isSpecialPart;
    const levelSelectId = isAdd ? 'addLevel' : 'searchLevel';
    document.getElementById(levelSelectId).required = isAdd && !isSpecialPart;

    // 翅膀/符咒时品质非必填
    const qualitySelectId = isAdd ? 'addQuality' : 'searchQuality';
    document.getElementById(qualitySelectId).required = isAdd && !isNoQuality;

    // 面具/首饰时隐藏改造选项
    const remodelSelectId = isAdd ? 'addRemodelType' : 'searchRemodelType';
    const remodelGroup = document.getElementById(remodelSelectId).closest('.form-group');
    remodelGroup.style.display = isSpecialPart ? 'none' : 'block';
    if (isSpecialPart) {
        document.getElementById(remodelSelectId).value = '';
    }

    updateWeaponAttrVisibility(
        partSelectId,
        isAdd ? 'addWeaponAttrs' : 'searchWeaponAttrs'
    );
    updateTopAttrVisibility(
        partSelectId,
        isAdd ? 'addTopAttrs' : 'searchTopAttrs'
    );
    updateHelmetAttrVisibility(
        partSelectId,
        isAdd ? 'addHelmetAttrs' : 'searchHelmetAttrs'
    );
    updateGloveAttrVisibility(
        partSelectId,
        isAdd ? 'addGloveAttrs' : 'searchGloveAttrs'
    );
    updateBottomAttrVisibility(
        partSelectId,
        isAdd ? 'addBottomAttrs' : 'searchBottomAttrs'
    );
    updateShoeAttrVisibility(
        partSelectId,
        isAdd ? 'addShoeAttrs' : 'searchShoeAttrs'
    );
    updateMaskAttrVisibility(
        partSelectId,
        isAdd ? 'addMaskAttrs' : 'searchMaskAttrs'
    );
    updateAccessoryAttrVisibility(
        partSelectId,
        isAdd ? 'addAccessoryAttrs' : 'searchAccessoryAttrs'
    );
    updateWingAttrVisibility(
        partSelectId,
        isAdd ? 'addWingAttrs' : 'searchWingAttrs'
    );
            updateTalismanAttrVisibility(
                partSelectId,
                isAdd ? 'addTalismanAttrs' : 'searchTalismanAttrs'
            );
            updateJobSpecificDefenseFields(mode);
            refreshCustomSelects();
        }

async function loadEquipmentNames() {
    try {
        const response = await fetch(`${API_BASE}/catalog`);
                if (response.ok) {
                    equipmentCatalog = await response.json();
                    equipmentByName = new Map(equipmentCatalog.map(item => [item.name, item]));
                    equipmentNames = [...new Set(equipmentCatalog.map(item => item.name))].sort();
                    defaultEquipmentNames = new Set(equipmentNames);
                    if (typeof loadUserOptions === 'function') {
                        await loadUserOptions('equipment');
                        if (document.getElementById('addExtraAttrs')) {
                            refreshEquipmentExtraRows('add');
                            refreshEquipmentExtraRows('search');
                        }
                    }
                }
    } catch (error) {
        console.error('加载装备名称列表失败:', error);
    }
}

function autofillEquipmentFields(nameInputId, levelId, jobId, partId, mode) {
    const equipment = equipmentByName.get(document.getElementById(nameInputId).value.trim());
    if (!equipment) {
        return;
    }

    document.getElementById(levelId).value = String(equipment.level);
            document.getElementById(jobId).value = equipment.job;
            document.getElementById(partId).value = equipment.part;
            updatePartAttrVisibility(mode);
            refreshCustomSelects();
        }

function hideEquipmentOptions(listId) {
    document.getElementById(listId).style.display = 'none';
}

function renderEquipmentOptions(config, showAll = false) {
    const input = document.getElementById(config.inputId);
    const list = document.getElementById(config.listId);
    const keyword = input.value.trim();
    const names = showAll || !keyword
        ? equipmentNames
        : equipmentNames.filter(name => name.includes(keyword));

    list.innerHTML = '';
    names.forEach(name => {
        const option = document.createElement('div');
        option.className = 'autocomplete-option';
        option.textContent = name;
        option.addEventListener('mousedown', event => {
            event.preventDefault();
            input.value = name;
            hideEquipmentOptions(config.listId);
            autofillEquipmentFields(config.inputId, config.levelId, config.jobId, config.partId, config.mode);
        });
        list.appendChild(option);
    });
    list.style.display = names.length > 0 ? 'block' : 'none';
}

function setupEquipmentAutocomplete(config) {
    const input = document.getElementById(config.inputId);
    document.getElementById(config.toggleId).addEventListener('mousedown', event => {
        event.preventDefault();
        renderEquipmentOptions(config, true);
    });
    input.addEventListener('input', () => {
        renderEquipmentOptions(config);
        autofillEquipmentFields(config.inputId, config.levelId, config.jobId, config.partId, config.mode);
    });
    input.addEventListener('focus', () => {
        if (input.value.trim()) {
            renderEquipmentOptions(config);
        }
    });
}

function updatePriceInputClass() {
    const input = document.getElementById('addPrice');
    input.classList.remove(...priceClasses);
    if (input.value) {
        input.classList.add(getPriceClass(Number(input.value)));
    }
}

function limitPriceInput() {
    const input = document.getElementById('addPrice');
    input.value = input.value.replace(/\D/g, '').slice(0, 11);
    if (Number(input.value) > MAX_PRICE) {
        input.value = String(MAX_PRICE);
    }
    updatePriceInputClass();
}

document.addEventListener('DOMContentLoaded', () => {
            setupAttributeSelects();
            enhanceAllCustomSelects();
            loadEquipmentNames();
    setupEquipmentOcr();
    setupEquipmentAutocomplete({
        inputId: 'addName',
        toggleId: 'addNameToggle',
        listId: 'addNameOptions',
        levelId: 'addLevel',
        jobId: 'addJob',
        partId: 'addPart',
        mode: 'add'
    });
    setupEquipmentAutocomplete({
        inputId: 'searchName',
        toggleId: 'searchNameToggle',
        listId: 'searchNameOptions',
        levelId: 'searchLevel',
        jobId: 'searchJob',
        partId: 'searchPart',
        mode: 'search'
    });
    updatePartAttrVisibility('add');
    updatePartAttrVisibility('search');
    updatePriceInputClass();
    resetEquipmentExtraRows('add');
    resetEquipmentExtraRows('search');
    document.getElementById('addExtraAttrRow')?.addEventListener('click', () => addEquipmentExtraRow('add'));
    document.getElementById('searchExtraAttrRow')?.addEventListener('click', () => addEquipmentExtraRow('search'));
    document.getElementById('saveAddExtraOptions')?.addEventListener('click', () => saveEquipmentExtraOptions('add'));
    document.getElementById('saveSearchExtraOptions')?.addEventListener('click', () => saveEquipmentExtraOptions('search'));
});

document.getElementById('addPart').addEventListener('change', () => {
    updatePartAttrVisibility('add');
});

document.getElementById('searchPart').addEventListener('change', () => {
    updatePartAttrVisibility('search');
});

document.getElementById('addJob').addEventListener('change', () => {
    updatePartAttrVisibility('add');
});

document.getElementById('searchJob').addEventListener('change', () => {
    updatePartAttrVisibility('search');
});

document.getElementById('addPrice').addEventListener('input', limitPriceInput);

document.addEventListener('click', event => {
    if (!event.target.closest('.autocomplete')) {
        hideEquipmentOptions('addNameOptions');
        hideEquipmentOptions('searchNameOptions');
    }
});

function formatAttrRange(label, min, max) {
    if (min === null || max === null) {
        return '';
    }
    return min === max ? `${label}+${min}` : `${label}+${min}～+${max}`;
}

function getJobClass(job) {
    return `job-${job}`;
}

let equipmentOcrImageFile = null;
let equipmentOcrParsedFields = null;
let equipmentOcrPreviewUrl = '';

const equipmentOcrFieldLabels = {
    name: '装备名称',
    level: '等级',
    job: '职业',
    part: '部位',
    quality: '品质',
    remodel_type: '改造',
    attack: '物攻',
    strength: '武力',
    crit: '必伤',
    speed: '奋迅',
    magic_attack_min: '魔攻',
    magic_attack_max: '魔攻',
    damage_bonus: '伤害强化',
    remodel_attr: '改造属性',
    remodel_attr_level: '改造属性等级',
    four_damage: '四象伤害',
    top_magic_defense: '上装魔防',
    top_physical_defense: '上装物防',
    top_guard_resist_level: '禁卫抗性等级',
    top_physical_defense_bonus: '上装物防强化',
    top_magic_defense_bonus: '上装魔防强化',
    top_remodel_attr_level: '上装改造属性等级',
    top_four_symbol: '上装四象',
    helmet_physical_defense: '头部物防',
    helmet_magic_defense: '头部魔防',
    helmet_constitution: '头部体质',
    helmet_physical_defense_bonus: '头部物防强化',
    helmet_magic_defense_bonus: '头部魔防强化',
    helmet_remodel_attr: '头部改造属性',
    helmet_remodel_attr_level: '头部改造属性等级',
    helmet_four_symbol: '头部四象',
    glove_strength: '手套武力',
    glove_speed_resist_level: '奋迅抗性等级',
    glove_damage_bonus: '手套伤害强化',
    glove_crit_damage_level: '手套必伤',
    glove_four_symbol: '手套四象',
    bottom_physical_defense: '下装物防',
    bottom_magic_defense: '下装魔防',
    bottom_constitution: '下装体质',
    bottom_physical_defense_bonus: '下装物防强化',
    bottom_magic_defense_bonus: '下装魔防强化',
    bottom_fairy_spell_level: '下装仙法',
    bottom_four_symbol: '下装四象',
    shoe_speed: '鞋子速度',
    shoe_jump: '鞋子跳跃',
    shoe_evasion: '鞋子回避',
    shoe_remodel_attr: '鞋子改造属性',
    shoe_bind_level: '鞋子改造属性等级',
    shoe_four_symbol: '鞋子四象',
    enhance_level: '强化',
    open_holes: '开孔',
    hole_status: '孔状态',
    prestige: '声望',
    old_prestige: '旧声望',
    inlay: '镶嵌',
    creator: '铸造者',
    life: '生命',
    skill_attr_name: '技能属性名',
    skill_attr_level: '技能等级',
    riyue_skill_level: '日月如箭',
    base_hit: '命中',
    intelligence: '智力',
    yao_resist_level: '妖法抗性等级',
    stamina: '体力',
    agility: '灵活',
    blood_bonus: '血气增加',
    xuanli_bonus: '玄力增加',
    remodel_hit: '改造命中',
    ningshen_level: '宁神'
};

function escapeEquipmentHtml(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    }[char]));
}

function setEquipmentOcrImage(file) {
    if (!file || !file.type.startsWith('image/')) {
        showMessage('equipmentOcrMessage', '请上传或粘贴图片文件', 'error');
        return;
    }
    equipmentOcrImageFile = file;
    equipmentOcrParsedFields = null;
    document.getElementById('equipmentOcrApply').disabled = true;
    document.getElementById('equipmentOcrRawText').value = '';
    document.getElementById('equipmentOcrFields').innerHTML = '';
    if (equipmentOcrPreviewUrl) {
        URL.revokeObjectURL(equipmentOcrPreviewUrl);
    }
    equipmentOcrPreviewUrl = URL.createObjectURL(file);
    const preview = document.getElementById('equipmentOcrPreview');
    preview.src = equipmentOcrPreviewUrl;
    preview.style.display = 'block';
    document.getElementById('equipmentOcrPlaceholder').style.display = 'none';
}

function renderEquipmentOcrFields(fields, warnings = []) {
    const fieldBox = document.getElementById('equipmentOcrFields');
    const chips = Object.entries(fields || {})
        .filter(([key]) => key !== 'ocr_note')
        .map(([key, value]) => `<span class="equipment-ocr-chip">${equipmentOcrFieldLabels[key] || key}: ${escapeEquipmentHtml(String(value))}</span>`);
    warnings.forEach(warning => {
        chips.push(`<span class="equipment-ocr-chip">${escapeEquipmentHtml(warning)}</span>`);
    });
    if (fields?.ocr_note) {
        chips.push(`<span class="equipment-ocr-chip">${escapeEquipmentHtml(fields.ocr_note)}</span>`);
    }
    fieldBox.innerHTML = chips.length ? chips.join('') : '<span class="equipment-ocr-chip">未识别到可填字段</span>';
}

function setEquipmentSelectValue(id, value) {
    if (value === undefined || value === null || value === '') return;
    const select = document.getElementById(id);
    const normalized = String(value);
    if (typeof setSelectCustomValue === 'function') {
        const existingText = Array.from(select.options).find(option => option.value === normalized)?.textContent || normalized;
        setSelectCustomValue(select, normalized, existingText);
    } else {
        select.value = normalized;
    }
    select.dispatchEvent(new Event('change', { bubbles: true }));
}

function applyEquipmentOcrFields() {
    if (!equipmentOcrParsedFields) return;
    const fields = equipmentOcrParsedFields;
    if (fields.name) {
        document.getElementById('addName').value = fields.name;
    }
    ['level', 'job', 'part', 'quality'].forEach(key => {
        const idMap = {
            level: 'addLevel',
            job: 'addJob',
            part: 'addPart',
            quality: 'addQuality'
        };
        setEquipmentSelectValue(idMap[key], fields[key]);
    });
    setEquipmentSelectValue('addRemodelType', fields.remodel_type);
    updatePartAttrVisibility('add');
    setEquipmentSelectValue('addAttack', fields.attack);
    setEquipmentSelectValue('addMagicAttack', fields.magic_attack_min);
    setEquipmentSelectValue('addStrength', fields.strength);
    setEquipmentSelectValue('addCrit', fields.crit);
    setEquipmentSelectValue('addSpeed', fields.speed);
    setEquipmentSelectValue('addDamageBonus', fields.damage_bonus);
    setEquipmentSelectValue('addRemodelAttr', fields.remodel_attr);
    setEquipmentSelectValue('addRemodelAttrLevel', fields.remodel_attr_level);
    setEquipmentSelectValue('addFourDamage', fields.four_damage);
    setEquipmentSelectValue('addTopMagicDefense', fields.top_magic_defense);
    setEquipmentSelectValue('addTopPhysicalDefense', fields.top_physical_defense);
    setEquipmentSelectValue('addTopGuardResistLevel', fields.top_guard_resist_level);
    setEquipmentSelectValue('addTopPhysicalDefenseBonus', fields.top_physical_defense_bonus);
    setEquipmentSelectValue('addTopMagicDefenseBonus', fields.top_magic_defense_bonus);
    setEquipmentSelectValue('addTopRemodelAttrLevel', fields.top_remodel_attr_level);
    setEquipmentSelectValue('addTopFourSymbol', fields.top_four_symbol);
    setEquipmentSelectValue('addHelmetPhysicalDefense', fields.helmet_physical_defense);
    setEquipmentSelectValue('addHelmetMagicDefense', fields.helmet_magic_defense);
    setEquipmentSelectValue('addHelmetConstitution', fields.helmet_constitution);
    setEquipmentSelectValue('addHelmetPhysicalDefenseBonus', fields.helmet_physical_defense_bonus);
    setEquipmentSelectValue('addHelmetMagicDefenseBonus', fields.helmet_magic_defense_bonus);
    setEquipmentSelectValue('addHelmetRemodelAttr', fields.helmet_remodel_attr);
    setEquipmentSelectValue('addHelmetRemodelAttrLevel', fields.helmet_remodel_attr_level);
    setEquipmentSelectValue('addHelmetFourSymbol', fields.helmet_four_symbol);
    setEquipmentSelectValue('addGloveStrength', fields.glove_strength);
    setEquipmentSelectValue('addGloveSpeedResistLevel', fields.glove_speed_resist_level);
    setEquipmentSelectValue('addGloveDamageBonus', fields.glove_damage_bonus);
    setEquipmentSelectValue('addGloveCritDamageLevel', fields.glove_crit_damage_level);
    setEquipmentSelectValue('addGloveFourSymbol', fields.glove_four_symbol);
    setEquipmentSelectValue('addBottomPhysicalDefense', fields.bottom_physical_defense);
    setEquipmentSelectValue('addBottomMagicDefense', fields.bottom_magic_defense);
    setEquipmentSelectValue('addBottomConstitution', fields.bottom_constitution);
    setEquipmentSelectValue('addBottomPhysicalDefenseBonus', fields.bottom_physical_defense_bonus);
    setEquipmentSelectValue('addBottomMagicDefenseBonus', fields.bottom_magic_defense_bonus);
    setEquipmentSelectValue('addBottomFairySpellLevel', fields.bottom_fairy_spell_level);
    setEquipmentSelectValue('addBottomFourSymbol', fields.bottom_four_symbol);
    if (fields.shoe_speed !== undefined && fields.shoe_speed !== null) {
        document.getElementById('addShoeSpeed').value = fields.shoe_speed;
    }
    if (fields.shoe_jump !== undefined && fields.shoe_jump !== null) {
        document.getElementById('addShoeJump').value = fields.shoe_jump;
    }
    setEquipmentSelectValue('addShoeEvasion', fields.shoe_evasion);
    setEquipmentSelectValue('addShoeRemodelAttr', fields.shoe_remodel_attr);
    setEquipmentSelectValue('addShoeBindLevel', fields.shoe_bind_level);
    setEquipmentSelectValue('addShoeFourSymbol', fields.shoe_four_symbol);
    setEquipmentExtraRowsFromFields(fields);
    refreshCustomSelects();
    showMessage('equipmentOcrMessage', '已填入表单，请核对后填写价格并录入', 'success');
}

async function recognizeEquipmentOcrImage() {
    if (!equipmentOcrImageFile) {
        showMessage('equipmentOcrMessage', '请先选择或粘贴装备截图', 'error');
        return;
    }
    const button = document.getElementById('equipmentOcrRun');
    button.disabled = true;
    button.textContent = '识别中...';
    const formData = new FormData();
    formData.append('image', equipmentOcrImageFile);
    try {
        const response = await fetch(`${API_BASE}/ocr`, {
            method: 'POST',
            body: formData
        });
        const result = await response.json();
        if (!response.ok) {
            showMessage('equipmentOcrMessage', `识别失败: ${result.detail || '未知错误'}`, 'error');
            return;
        }
        equipmentOcrParsedFields = result.fields || {};
        document.getElementById('equipmentOcrRawText').value = result.raw_text || '';
        renderEquipmentOcrFields(equipmentOcrParsedFields, result.warnings || []);
        document.getElementById('equipmentOcrApply').disabled = Object.keys(equipmentOcrParsedFields)
            .filter(key => key !== 'ocr_note').length === 0;
        showMessage('equipmentOcrMessage', '识别完成，请核对后填入表单', 'success');
    } catch (error) {
        showMessage('equipmentOcrMessage', `网络错误: ${error.message}`, 'error');
    } finally {
        button.disabled = false;
        button.textContent = '识别截图';
    }
}

function setupEquipmentOcr() {
    const fileInput = document.getElementById('equipmentOcrImage');
    if (!fileInput) return;
    fileInput.addEventListener('change', event => {
        setEquipmentOcrImage(event.target.files[0]);
    });
    document.getElementById('equipmentOcrRun').addEventListener('click', recognizeEquipmentOcrImage);
    document.getElementById('equipmentOcrApply').addEventListener('click', applyEquipmentOcrFields);
    document.addEventListener('paste', event => {
        if (!document.getElementById('pageEquipment').classList.contains('active')) return;
        const imageItem = Array.from(event.clipboardData?.items || []).find(item => item.type.startsWith('image/'));
        if (!imageItem) return;
        setEquipmentOcrImage(imageItem.getAsFile());
        showMessage('equipmentOcrMessage', '已读取粘贴截图，可以开始识别', 'success');
    });
}

async function deleteEquipment(id, button) {
    if (!await confirmAction('确定要删除这条装备价格记录吗？')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/${id}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            const row = button.closest('tr');
            row.remove();
            showMessage('searchResult', '删除成功', 'success');
        } else {
            const error = await response.json();
            showMessage('searchResult', `删除失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('searchResult', `网络错误: ${error.message}`, 'error');
    }
}

document.getElementById('addForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const part = document.getElementById('addPart').value;
    let job = document.getElementById('addJob').value;
    // 面具/首饰时如果职业为空，设置为"通用"
    if ((part === '面具' || part === '首饰') && !job) {
        job = '通用';
    }
    const data = {
        name: document.getElementById('addName').value,
        level: parseInt(document.getElementById('addLevel').value) || 0,
        job,
        part,
        quality: document.getElementById('addQuality').value || null,
        remodel_type: (part === '面具' || part === '首饰' || part === '翅膀' || part === '符咒') ? null : (document.getElementById('addRemodelType').value || null),
        price: parseFloat(document.getElementById('addPrice').value)
    };

    if (data.price > MAX_PRICE) {
        showMessage('addMessage', '价格不能超过100亿', 'error');
        return;
    }

    if (part === '武器') {
        const attack = parseInt(document.getElementById('addAttack').value);
        if (!Number.isNaN(attack)) {
            data.attack_min = attack;
            data.attack_max = attack;
        }

        const magicAttack = document.getElementById('addMagicAttack').value;
        const strength = document.getElementById('addStrength').value;
        const crit = document.getElementById('addCrit').value;
        const speed = document.getElementById('addSpeed').value;
        const damageBonus = document.getElementById('addDamageBonus').value;
        const remodelAttr = document.getElementById('addRemodelAttr').value;
        const remodelAttrLevel = document.getElementById('addRemodelAttrLevel').value;
        const fourDamage = document.getElementById('addFourDamage').value;

        if (magicAttack) {
            data.magic_attack_min = parseInt(magicAttack);
            data.magic_attack_max = parseInt(magicAttack);
        }
        if (strength) {
            data.strength_min = parseInt(strength);
            data.strength_max = parseInt(strength);
        }
        if (crit) {
            data.crit_min = parseInt(crit);
            data.crit_max = parseInt(crit);
        }
        if (speed) {
            data.speed_min = parseInt(speed);
            data.speed_max = parseInt(speed);
        }
        if (damageBonus) data.damage_bonus = parseInt(damageBonus);
        if (remodelAttr) data.remodel_attr = remodelAttr;
        if (remodelAttrLevel) data.remodel_attr_level = parseInt(remodelAttrLevel);
        if (fourDamage) data.four_damage = parseInt(fourDamage);
    }
    if (part === '上装') {
        const topMagicDefense = document.getElementById('addTopMagicDefense').value;
        const topPhysicalDefense = document.getElementById('addTopPhysicalDefense').value;
        const topGuardResistLevel = document.getElementById('addTopGuardResistLevel').value;
        const topPhysicalDefenseBonus = document.getElementById('addTopPhysicalDefenseBonus').value;
        const topMagicDefenseBonus = document.getElementById('addTopMagicDefenseBonus').value;
        const topRemodelAttrLevel = document.getElementById('addTopRemodelAttrLevel').value;
        const topFourSymbol = document.getElementById('addTopFourSymbol').value;

        if (topMagicDefense) data.top_magic_defense = parseInt(topMagicDefense);
        if (topPhysicalDefense) data.top_physical_defense = parseInt(topPhysicalDefense);
        if (topGuardResistLevel) data.top_guard_resist_level = parseInt(topGuardResistLevel);
        if (topPhysicalDefenseBonus) data.top_physical_defense_bonus = parseInt(topPhysicalDefenseBonus);
        if (topMagicDefenseBonus) data.top_magic_defense_bonus = parseInt(topMagicDefenseBonus);
        if (topRemodelAttrLevel) data.top_remodel_attr_level = parseInt(topRemodelAttrLevel);
        if (topFourSymbol) data.top_four_symbol = parseInt(topFourSymbol);
    }
    if (part === '头部') {
        const helmetPhysicalDefense = document.getElementById('addHelmetPhysicalDefense').value;
        const helmetMagicDefense = document.getElementById('addHelmetMagicDefense').value;
        const helmetConstitution = document.getElementById('addHelmetConstitution').value;
        const helmetPhysicalDefenseBonus = document.getElementById('addHelmetPhysicalDefenseBonus').value;
        const helmetMagicDefenseBonus = document.getElementById('addHelmetMagicDefenseBonus').value;
        const helmetRemodelAttr = document.getElementById('addHelmetRemodelAttr').value;
        const helmetRemodelAttrLevel = document.getElementById('addHelmetRemodelAttrLevel').value;
        const helmetFourSymbol = document.getElementById('addHelmetFourSymbol').value;

        if (helmetPhysicalDefense) data.helmet_physical_defense = parseInt(helmetPhysicalDefense);
        if (helmetMagicDefense) data.helmet_magic_defense = parseInt(helmetMagicDefense);
        if (helmetConstitution) data.helmet_constitution = parseInt(helmetConstitution);
        if (helmetPhysicalDefenseBonus) data.helmet_physical_defense_bonus = parseInt(helmetPhysicalDefenseBonus);
        if (helmetMagicDefenseBonus) data.helmet_magic_defense_bonus = parseInt(helmetMagicDefenseBonus);
        if (helmetRemodelAttr) data.helmet_remodel_attr = helmetRemodelAttr;
        if (helmetRemodelAttrLevel) data.helmet_remodel_attr_level = parseInt(helmetRemodelAttrLevel);
        if (helmetFourSymbol) data.helmet_four_symbol = parseInt(helmetFourSymbol);
    }
    if (part === '手套') {
        const gloveStrength = document.getElementById('addGloveStrength').value;
        const gloveSpeedResistLevel = document.getElementById('addGloveSpeedResistLevel').value;
        const gloveDamageBonus = document.getElementById('addGloveDamageBonus').value;
        const gloveCritDamageLevel = document.getElementById('addGloveCritDamageLevel').value;
        const gloveFourSymbol = document.getElementById('addGloveFourSymbol').value;

        if (gloveStrength) data.glove_strength = parseInt(gloveStrength);
        if (gloveSpeedResistLevel) data.glove_speed_resist_level = parseInt(gloveSpeedResistLevel);
        if (gloveDamageBonus) data.glove_damage_bonus = parseInt(gloveDamageBonus);
        if (gloveCritDamageLevel) data.glove_crit_damage_level = parseInt(gloveCritDamageLevel);
        if (gloveFourSymbol) data.glove_four_symbol = parseInt(gloveFourSymbol);
    }
    if (part === '下装') {
        const bottomPhysicalDefense = document.getElementById('addBottomPhysicalDefense').value;
        const bottomMagicDefense = document.getElementById('addBottomMagicDefense').value;
        const bottomConstitution = document.getElementById('addBottomConstitution').value;
        const bottomPhysicalDefenseBonus = document.getElementById('addBottomPhysicalDefenseBonus').value;
        const bottomMagicDefenseBonus = document.getElementById('addBottomMagicDefenseBonus').value;
        const bottomFairySpellLevel = document.getElementById('addBottomFairySpellLevel').value;
        const bottomFourSymbol = document.getElementById('addBottomFourSymbol').value;

        if (bottomPhysicalDefense) data.bottom_physical_defense = parseInt(bottomPhysicalDefense);
        if (bottomMagicDefense) data.bottom_magic_defense = parseInt(bottomMagicDefense);
        if (bottomConstitution) data.bottom_constitution = parseInt(bottomConstitution);
        if (bottomPhysicalDefenseBonus) data.bottom_physical_defense_bonus = parseInt(bottomPhysicalDefenseBonus);
        if (bottomMagicDefenseBonus) data.bottom_magic_defense_bonus = parseInt(bottomMagicDefenseBonus);
        if (bottomFairySpellLevel) data.bottom_fairy_spell_level = parseInt(bottomFairySpellLevel);
        if (bottomFourSymbol) data.bottom_four_symbol = parseInt(bottomFourSymbol);
    }
    if (part === '鞋子') {
        const shoeSpeed = document.getElementById('addShoeSpeed').value;
        const shoeJump = document.getElementById('addShoeJump').value;
        const shoeEvasion = document.getElementById('addShoeEvasion').value;
        const shoeRemodelAttr = document.getElementById('addShoeRemodelAttr').value;
        const shoeBindLevel = document.getElementById('addShoeBindLevel').value;
        const shoeFourSymbol = document.getElementById('addShoeFourSymbol').value;

        if (shoeSpeed) data.shoe_speed = parseInt(shoeSpeed);
        if (shoeJump) data.shoe_jump = parseInt(shoeJump);
        if (shoeEvasion) data.shoe_evasion = parseInt(shoeEvasion);
        if (shoeRemodelAttr) data.shoe_remodel_attr = shoeRemodelAttr;
        if (shoeBindLevel) data.shoe_bind_level = parseInt(shoeBindLevel);
        if (shoeFourSymbol) data.shoe_four_symbol = parseInt(shoeFourSymbol);
    }
    if (part === '面具') {
        const maskExplosionHole = document.getElementById('addMaskExplosionHole').value;

        if (maskExplosionHole) data.mask_explosion_hole = parseInt(maskExplosionHole);
    }
    if (part === '首饰') {
        const accessoryStrength = document.getElementById('addAccessoryStrength').value;
        const accessoryExplosionHole = document.getElementById('addAccessoryExplosionHole').value;
        const accessorySpeed = document.getElementById('addAccessorySpeed').value;
        const accessoryJump = document.getElementById('addAccessoryJump').value;

        if (accessoryStrength) data.accessory_strength = parseInt(accessoryStrength);
        if (accessoryExplosionHole) data.accessory_explosion_hole = parseInt(accessoryExplosionHole);
        if (accessorySpeed) data.accessory_speed = parseInt(accessorySpeed);
        if (accessoryJump) data.accessory_jump = parseInt(accessoryJump);
    }
    if (part === '翅膀') {
        const wingExplosionHole = document.getElementById('addWingExplosionHole').value;

        if (wingExplosionHole) data.wing_explosion_hole = parseInt(wingExplosionHole);
    }
    if (part === '符咒') {
        const talismanExplosionHole = document.getElementById('addTalismanExplosionHole').value;
        const talismanNote = document.getElementById('addTalismanNote').value;

        if (talismanExplosionHole) data.talisman_explosion_hole = parseInt(talismanExplosionHole);
        if (talismanNote) data.talisman_note = parseInt(talismanNote);
    }
    applyEquipmentExtraAttributesToData(data, 'add');

    try {
        const response = await fetch(`${API_BASE}/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        if (response.ok) {
            const result = await response.json();
                    showMessage('addMessage', `成功录入: ${result.name} - ${formatPrice(result.price)}金币`, 'success');
                    if (typeof saveEquipmentOptionsFromRecord === 'function') {
                        saveEquipmentOptionsFromRecord(data);
                    }
                    document.getElementById('addForm').reset();
                    resetEquipmentExtraRows('add');
                    updatePartAttrVisibility('add');
                    updatePriceInputClass();
                    refreshCustomSelects();
                } else {
            const error = await response.json();
            showMessage('addMessage', `录入失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('addMessage', `网络错误: ${error.message}`, 'error');
    }
});

document.getElementById('searchForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const name = document.getElementById('searchName').value;
    const level = document.getElementById('searchLevel').value;
    const job = document.getElementById('searchJob').value;
    const part = document.getElementById('searchPart').value;
    const quality = document.getElementById('searchQuality').value;
    const remodelType = document.getElementById('searchRemodelType').value;
    const attack = document.getElementById('searchAttack').value;
    const magicAttack = document.getElementById('searchMagicAttack').value;
    const strength = document.getElementById('searchStrength').value;
    const crit = document.getElementById('searchCrit').value;
    const speed = document.getElementById('searchSpeed').value;
    const damageBonus = document.getElementById('searchDamageBonus').value;
    const remodelAttr = document.getElementById('searchRemodelAttr').value;
    const remodelAttrLevel = document.getElementById('searchRemodelAttrLevel').value;
    const fourDamage = document.getElementById('searchFourDamage').value;
    const topMagicDefense = document.getElementById('searchTopMagicDefense').value;
    const topPhysicalDefense = document.getElementById('searchTopPhysicalDefense').value;
    const topGuardResistLevel = document.getElementById('searchTopGuardResistLevel').value;
    const topPhysicalDefenseBonus = document.getElementById('searchTopPhysicalDefenseBonus').value;
    const topMagicDefenseBonus = document.getElementById('searchTopMagicDefenseBonus').value;
    const topRemodelAttrLevel = document.getElementById('searchTopRemodelAttrLevel').value;
    const topFourSymbol = document.getElementById('searchTopFourSymbol').value;
    const helmetPhysicalDefense = document.getElementById('searchHelmetPhysicalDefense').value;
    const helmetMagicDefense = document.getElementById('searchHelmetMagicDefense').value;
    const helmetConstitution = document.getElementById('searchHelmetConstitution').value;
    const helmetPhysicalDefenseBonus = document.getElementById('searchHelmetPhysicalDefenseBonus').value;
    const helmetMagicDefenseBonus = document.getElementById('searchHelmetMagicDefenseBonus').value;
    const helmetRemodelAttr = document.getElementById('searchHelmetRemodelAttr').value;
    const helmetRemodelAttrLevel = document.getElementById('searchHelmetRemodelAttrLevel').value;
    const helmetFourSymbol = document.getElementById('searchHelmetFourSymbol').value;
    const gloveStrength = document.getElementById('searchGloveStrength').value;
    const gloveSpeedResistLevel = document.getElementById('searchGloveSpeedResistLevel').value;
    const gloveDamageBonus = document.getElementById('searchGloveDamageBonus').value;
    const gloveCritDamageLevel = document.getElementById('searchGloveCritDamageLevel').value;
    const gloveFourSymbol = document.getElementById('searchGloveFourSymbol').value;
    const bottomPhysicalDefense = document.getElementById('searchBottomPhysicalDefense').value;
    const bottomMagicDefense = document.getElementById('searchBottomMagicDefense').value;
    const bottomConstitution = document.getElementById('searchBottomConstitution').value;
    const bottomPhysicalDefenseBonus = document.getElementById('searchBottomPhysicalDefenseBonus').value;
    const bottomMagicDefenseBonus = document.getElementById('searchBottomMagicDefenseBonus').value;
    const bottomFairySpellLevel = document.getElementById('searchBottomFairySpellLevel').value;
    const bottomFourSymbol = document.getElementById('searchBottomFourSymbol').value;
    const shoeSpeed = document.getElementById('searchShoeSpeed').value;
    const shoeJump = document.getElementById('searchShoeJump').value;
    const shoeEvasion = document.getElementById('searchShoeEvasion').value;
    const shoeRemodelAttr = document.getElementById('searchShoeRemodelAttr').value;
    const shoeBindLevel = document.getElementById('searchShoeBindLevel').value;
    const shoeFourSymbol = document.getElementById('searchShoeFourSymbol').value;

    if (!name) {
        showMessage('searchResult', '请输入装备名称', 'error');
        return;
    }

    const loading = document.getElementById('searchLoading');
    const resultDiv = document.getElementById('searchResult');
    loading.style.display = 'block';
    resultDiv.innerHTML = '';

    let url = `${API_BASE}/search`;
    const params = new URLSearchParams();
    
    if (name) params.append('name', name);
    if (level) params.append('level', level);
    if (job) params.append('job', job);
    if (part) params.append('part', part);
    if (quality) params.append('quality', quality);
    if (remodelType) params.append('remodel_type', remodelType);
    if (part === '武器') {
        if (attack) params.append('attack', attack);
        if (magicAttack) params.append('magic_attack', magicAttack);
        if (strength) params.append('strength', strength);
        if (crit) params.append('crit', crit);
        if (speed) params.append('speed', speed);
        if (damageBonus) params.append('damage_bonus', damageBonus);
        if (remodelAttr) params.append('remodel_attr', remodelAttr);
        if (remodelAttrLevel) params.append('remodel_attr_level', remodelAttrLevel);
        if (fourDamage) params.append('four_damage', fourDamage);
    }
    if (part === '上装') {
        if (topMagicDefense) params.append('top_magic_defense', topMagicDefense);
        if (topPhysicalDefense) params.append('top_physical_defense', topPhysicalDefense);
        if (topGuardResistLevel) params.append('top_guard_resist_level', topGuardResistLevel);
        if (topPhysicalDefenseBonus) params.append('top_physical_defense_bonus', topPhysicalDefenseBonus);
        if (topMagicDefenseBonus) params.append('top_magic_defense_bonus', topMagicDefenseBonus);
        if (topRemodelAttrLevel) params.append('top_remodel_attr_level', topRemodelAttrLevel);
        if (topFourSymbol) params.append('top_four_symbol', topFourSymbol);
    }
    if (part === '头部') {
        if (helmetPhysicalDefense) params.append('helmet_physical_defense', helmetPhysicalDefense);
        if (helmetMagicDefense) params.append('helmet_magic_defense', helmetMagicDefense);
        if (helmetConstitution) params.append('helmet_constitution', helmetConstitution);
        if (helmetPhysicalDefenseBonus) params.append('helmet_physical_defense_bonus', helmetPhysicalDefenseBonus);
        if (helmetMagicDefenseBonus) params.append('helmet_magic_defense_bonus', helmetMagicDefenseBonus);
        if (helmetRemodelAttr) params.append('helmet_remodel_attr', helmetRemodelAttr);
        if (helmetRemodelAttrLevel) params.append('helmet_remodel_attr_level', helmetRemodelAttrLevel);
        if (helmetFourSymbol) params.append('helmet_four_symbol', helmetFourSymbol);
    }
    if (part === '手套') {
        if (gloveStrength) params.append('glove_strength', gloveStrength);
        if (gloveSpeedResistLevel) params.append('glove_speed_resist_level', gloveSpeedResistLevel);
        if (gloveDamageBonus) params.append('glove_damage_bonus', gloveDamageBonus);
        if (gloveCritDamageLevel) params.append('glove_crit_damage_level', gloveCritDamageLevel);
        if (gloveFourSymbol) params.append('glove_four_symbol', gloveFourSymbol);
    }
    if (part === '下装') {
        if (bottomPhysicalDefense) params.append('bottom_physical_defense', bottomPhysicalDefense);
        if (bottomMagicDefense) params.append('bottom_magic_defense', bottomMagicDefense);
        if (bottomConstitution) params.append('bottom_constitution', bottomConstitution);
        if (bottomPhysicalDefenseBonus) params.append('bottom_physical_defense_bonus', bottomPhysicalDefenseBonus);
        if (bottomMagicDefenseBonus) params.append('bottom_magic_defense_bonus', bottomMagicDefenseBonus);
        if (bottomFairySpellLevel) params.append('bottom_fairy_spell_level', bottomFairySpellLevel);
        if (bottomFourSymbol) params.append('bottom_four_symbol', bottomFourSymbol);
    }
    if (part === '鞋子') {
        if (shoeSpeed) params.append('shoe_speed', shoeSpeed);
        if (shoeJump) params.append('shoe_jump', shoeJump);
        if (shoeEvasion) params.append('shoe_evasion', shoeEvasion);
        if (shoeRemodelAttr) params.append('shoe_remodel_attr', shoeRemodelAttr);
        if (shoeBindLevel) params.append('shoe_bind_level', shoeBindLevel);
        if (shoeFourSymbol) params.append('shoe_four_symbol', shoeFourSymbol);
    }
    if (part === '面具') {
        const maskExplosionHole = document.getElementById('searchMaskExplosionHole').value;
        if (maskExplosionHole) params.append('mask_explosion_hole', maskExplosionHole);
    }
    if (part === '首饰') {
        const accessoryStrength = document.getElementById('searchAccessoryStrength').value;
        const accessoryExplosionHole = document.getElementById('searchAccessoryExplosionHole').value;
        const accessorySpeed = document.getElementById('searchAccessorySpeed').value;
        const accessoryJump = document.getElementById('searchAccessoryJump').value;
        if (accessoryStrength) params.append('accessory_strength', accessoryStrength);
        if (accessoryExplosionHole) params.append('accessory_explosion_hole', accessoryExplosionHole);
        if (accessorySpeed) params.append('accessory_speed', accessorySpeed);
        if (accessoryJump) params.append('accessory_jump', accessoryJump);
    }
    if (part === '翅膀') {
        const wingExplosionHole = document.getElementById('searchWingExplosionHole').value;
        if (wingExplosionHole) params.append('wing_explosion_hole', wingExplosionHole);
    }
    if (part === '符咒') {
        const talismanExplosionHole = document.getElementById('searchTalismanExplosionHole').value;
        const talismanNote = document.getElementById('searchTalismanNote').value;
        if (talismanExplosionHole) params.append('talisman_explosion_hole', talismanExplosionHole);
        if (talismanNote) params.append('talisman_note', talismanNote);
    }
    appendEquipmentExtraParams(params);

    try {
        const response = await fetch(`${url}?${params.toString()}`);
        const data = await response.json();

        loading.style.display = 'none';

        if (response.ok) {
            if (data.length === 0) {
                resultDiv.innerHTML = '<div class="empty-state">未找到匹配的装备</div>';
            } else {
                let html = `
                    <table>
                        <thead>
                            <tr>
                                <th>装备名称</th>
                                <th>等级</th>
                                <th>职业</th>
                                <th>部位</th>
                                <th>品质</th>
                                <th>属性</th>
                                <th>价格</th>
                                <th>记录日期</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody>
                `;
                
                data.forEach(item => {
                    const attrParts = [];
                    if (item.remodel_type) attrParts.push(`改造：${item.remodel_type}`);
                    if (item.part === '武器') {
                        attrParts.push(formatAttrRange('物攻', item.attack_min, item.attack_max));
                        attrParts.push(formatAttrRange('魔攻', item.magic_attack_min, item.magic_attack_max));
                        attrParts.push(formatAttrRange('武力', item.strength_min, item.strength_max));
                        attrParts.push(formatAttrRange('必伤', item.crit_min, item.crit_max));
                        attrParts.push(formatAttrRange('奋迅', item.speed_min, item.speed_max));
                        if (hasDisplayValue(item.damage_bonus)) attrParts.push(`伤害强化+${item.damage_bonus}`);
                        if (item.remodel_attr && hasDisplayValue(item.remodel_attr_level)) {
                            attrParts.push(`${item.remodel_attr}+${item.remodel_attr_level}`);
                        } else if (item.remodel_attr) {
                            attrParts.push(`改造属性：${item.remodel_attr}`);
                        } else if (hasDisplayValue(item.remodel_attr_level)) {
                            attrParts.push(`改造属性等级+${item.remodel_attr_level}`);
                        }
                        if (hasDisplayValue(item.four_damage)) attrParts.push(`四象伤害+${item.four_damage}`);
                    }
                    if (item.part === '上装') {
                        if (hasDisplayValue(item.top_magic_defense)) attrParts.push(`魔防+${item.top_magic_defense}`);
                        if (hasDisplayValue(item.top_physical_defense)) attrParts.push(`物防+${item.top_physical_defense}`);
                        if (hasDisplayValue(item.top_guard_resist_level)) attrParts.push(`禁卫抗性等级+${item.top_guard_resist_level}`);
                        if (hasDisplayValue(item.top_physical_defense_bonus)) attrParts.push(`物防强化+${item.top_physical_defense_bonus}`);
                        if (hasDisplayValue(item.top_magic_defense_bonus)) attrParts.push(`魔防强化+${item.top_magic_defense_bonus}`);
                        if (hasDisplayValue(item.top_remodel_attr_level)) attrParts.push(`禁卫+${item.top_remodel_attr_level}`);
                        if (hasDisplayValue(item.top_four_symbol)) attrParts.push(`四象+${item.top_four_symbol}`);
                    }
                    if (item.part === '头部') {
                        if (hasDisplayValue(item.helmet_physical_defense)) attrParts.push(`物防+${item.helmet_physical_defense}`);
                        if (hasDisplayValue(item.helmet_magic_defense)) attrParts.push(`魔防+${item.helmet_magic_defense}`);
                        if (hasDisplayValue(item.helmet_constitution)) attrParts.push(`体质+${item.helmet_constitution}`);
                        if (hasDisplayValue(item.helmet_physical_defense_bonus)) attrParts.push(`物防强化+${item.helmet_physical_defense_bonus}`);
                        if (hasDisplayValue(item.helmet_magic_defense_bonus)) attrParts.push(`魔防强化+${item.helmet_magic_defense_bonus}`);
                        if (item.helmet_remodel_attr && hasDisplayValue(item.helmet_remodel_attr_level)) {
                            attrParts.push(`${item.helmet_remodel_attr}+${item.helmet_remodel_attr_level}`);
                        } else if (item.helmet_remodel_attr) {
                            attrParts.push(`改造属性：${item.helmet_remodel_attr}`);
                        } else if (hasDisplayValue(item.helmet_remodel_attr_level)) {
                            attrParts.push(`改造属性等级+${item.helmet_remodel_attr_level}`);
                        }
                        if (hasDisplayValue(item.helmet_four_symbol)) attrParts.push(`四象+${item.helmet_four_symbol}`);
                    }
                    if (item.part === '手套') {
                        if (hasDisplayValue(item.glove_strength)) attrParts.push(`武力+${item.glove_strength}`);
                        if (hasDisplayValue(item.glove_speed_resist_level)) attrParts.push(`奋迅抗性等级+${item.glove_speed_resist_level}`);
                        if (hasDisplayValue(item.glove_damage_bonus)) attrParts.push(`伤害强化+${item.glove_damage_bonus}`);
                        if (hasDisplayValue(item.glove_crit_damage_level)) attrParts.push(`必伤+${item.glove_crit_damage_level}`);
                        if (hasDisplayValue(item.glove_four_symbol)) attrParts.push(`四象+${item.glove_four_symbol}`);
                    }
                    if (item.part === '下装') {
                        if (hasDisplayValue(item.bottom_physical_defense)) attrParts.push(`物防+${item.bottom_physical_defense}`);
                        if (hasDisplayValue(item.bottom_magic_defense)) attrParts.push(`魔防+${item.bottom_magic_defense}`);
                        if (hasDisplayValue(item.bottom_constitution)) attrParts.push(`体质+${item.bottom_constitution}`);
                        if (hasDisplayValue(item.bottom_physical_defense_bonus)) attrParts.push(`物防强化+${item.bottom_physical_defense_bonus}`);
                        if (hasDisplayValue(item.bottom_magic_defense_bonus)) attrParts.push(`魔防强化+${item.bottom_magic_defense_bonus}`);
                        if (hasDisplayValue(item.bottom_fairy_spell_level)) attrParts.push(`仙法+${item.bottom_fairy_spell_level}`);
                        if (hasDisplayValue(item.bottom_four_symbol)) attrParts.push(`四象+${item.bottom_four_symbol}`);
                    }
                    if (item.part === '鞋子') {
                        if (hasDisplayValue(item.shoe_speed)) attrParts.push(`速度+${item.shoe_speed}`);
                        if (hasDisplayValue(item.shoe_jump)) attrParts.push(`跳跃+${item.shoe_jump}`);
                        if (hasDisplayValue(item.shoe_evasion)) attrParts.push(`回避+${item.shoe_evasion}`);
                        if (hasDisplayValue(item.shoe_bind_level)) attrParts.push(`${item.shoe_remodel_attr || '缚足'}+${item.shoe_bind_level}`);
                        if (hasDisplayValue(item.shoe_four_symbol)) attrParts.push(`四象+${item.shoe_four_symbol}`);
                    }
                    if (item.part === '面具') {
                        if (item.raw_basic_attrs || item.raw_remodel_attrs || item.raw_main_attr) {
                            appendEquipmentRawAttrParts(attrParts, item);
                        } else {
                            attrParts.push(formatAttrRange('物攻', item.attack_min, item.attack_max));
                            attrParts.push(formatAttrRange('魔攻', item.magic_attack_min, item.magic_attack_max));
                            attrParts.push(formatAttrRange('奋迅', item.speed_min, item.speed_max));
                        }
                        if (hasDisplayValue(item.mask_explosion_hole)) attrParts.push(`爆孔：${item.mask_explosion_hole ? '是' : '否'}`);
                    }
                    if (item.part === '首饰') {
                        if (item.raw_basic_attrs || item.raw_remodel_attrs || item.raw_main_attr) {
                            appendEquipmentRawAttrParts(attrParts, item);
                        } else {
                            if (hasDisplayValue(item.accessory_strength)) attrParts.push(`武力+${item.accessory_strength}`);
                            if (hasDisplayValue(item.intelligence)) attrParts.push(`智力+${item.intelligence}`);
                            if (hasDisplayValue(item.accessory_speed)) attrParts.push(`速度+${item.accessory_speed}`);
                            if (hasDisplayValue(item.accessory_jump)) attrParts.push(`跳跃+${item.accessory_jump}`);
                        }
                        if (hasDisplayValue(item.accessory_explosion_hole)) attrParts.push(`爆孔：${item.accessory_explosion_hole ? '是' : '否'}`);
                    }
                    if (item.part === '翅膀') {
                        if (hasDisplayValue(item.wing_explosion_hole)) attrParts.push(`爆孔：${item.wing_explosion_hole ? '是' : '否'}`);
                    }
                    if (item.part === '符咒') {
                        if (item.raw_basic_attrs || item.raw_remodel_attrs || item.raw_main_attr) {
                            appendEquipmentRawAttrParts(attrParts, item);
                        }
                        if (hasDisplayValue(item.talisman_explosion_hole)) attrParts.push(`爆孔：${item.talisman_explosion_hole ? '是' : '否'}`);
                        if (hasDisplayValue(item.talisman_note)) attrParts.push(`${item.talisman_note}注`);
                    }
                    appendEquipmentExtraAttrParts(attrParts, item);
                    const attrs = attrParts.filter(Boolean).join('，') || '-';
                    const qualityClass = hasDisplayValue(item.quality) ? `quality-${item.quality}` : '';
                    const purchaseSummary = [
                        hasDisplayValue(item.level) ? `${item.level}级` : '',
                        item.job,
                        item.part,
                        item.quality,
                        attrs !== '-' ? attrs : ''
                    ].filter(Boolean).join('，');

                    html += `
                        <tr>
                            <td><strong class="${qualityClass}">${displayValue(item.name)}</strong></td>
                            <td>${displayValue(item.level)}</td>
                            <td><span class="job-badge ${getJobClass(item.job)}">${displayValue(item.job)}</span></td>
                            <td><span class="part-badge">${displayValue(item.part)}</span></td>
                            <td><span class="${qualityClass}">${displayValue(item.quality)}</span></td>
                            <td class="attr-text">${attrs}</td>
                            <td class="price-tag ${getPriceClass(item.price)}">${formatPrice(item.price)}</td>
                            <td>${displayValue(item.record_date)}</td>
                            <td>
                                ${purchaseButtonHtml('equipment', item.id, item.name, purchaseSummary, item.price)}
                                <button class="btn-danger" onclick="deleteEquipment(${item.id}, this)">删除</button>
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
