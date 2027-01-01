const optionFieldLabels = {
    equipment: {
        name: '装备名称',
        level: '等级',
        job: '职业',
        part: '部位',
        quality: '品质',
        remodel_type: '改造',
        attack: '物攻',
        magic_attack: '魔攻',
        strength: '武力',
        crit: '必伤',
        speed: '奋迅',
        damage_bonus: '伤害强化',
        remodel_attr: '武器改造属性',
        remodel_attr_level: '武器改造属性等级',
        four_damage: '四象伤害',
        top_magic_defense: '上装魔防',
        top_physical_defense: '上装物防',
        top_guard_resist_level: '上装禁卫抗性等级',
        top_physical_defense_bonus: '上装物防强化',
        top_magic_defense_bonus: '上装魔防强化',
        top_remodel_attr_level: '上装禁卫',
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
        glove_speed_resist_level: '手套奋迅抗性等级',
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
        shoe_evasion: '鞋子回避',
        shoe_bind_level: '鞋子缚足',
        shoe_four_symbol: '鞋子四象',
        accessory_strength: '首饰武力',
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
    },
    yuanshen: {
        name: '元神名称',
        physical_attack_growth: '物攻成长',
        magic_attack_growth: '法攻成长',
        physical_defense_growth: '物防成长',
        magic_defense_growth: '法防成长',
        attack_match_growth: '攻配成长',
        defense_match_growth: '防配成长',
        skill: '技能',
        special: '特技'
    },
    lingpo: {
        type: '类型',
        name: '名称',
        color: '颜色等级',
        level: '等级',
        advanced: '进阶',
        opened: '开灵'
    },
    aoyi: {
        name: '奥义名称',
        skill: '奥义技能'
    },
    lingshou: {
        type: '类型',
        grade: '品级',
        name: '灵兽名称',
        mutation: '变异效果',
        skill: '技能',
        skill_level: '技能等级'
    },
    lingzhu: {
        name: '灵珠名称',
        color: '颜色',
        type: '类型'
    },
    other_items: {
        name: '名称'
    },
    partners: {
        name: '子女名称'
    }
};

const equipmentOptionSelectMap = {
    level: ['addLevel', 'searchLevel'],
    job: ['addJob', 'searchJob'],
    part: ['addPart', 'searchPart'],
    quality: ['addQuality', 'searchQuality'],
    remodel_type: ['addRemodelType', 'searchRemodelType'],
    attack: ['addAttack', 'searchAttack'],
    magic_attack: ['addMagicAttack', 'searchMagicAttack'],
    strength: ['addStrength', 'searchStrength'],
    crit: ['addCrit', 'searchCrit'],
    speed: ['addSpeed', 'searchSpeed'],
    damage_bonus: ['addDamageBonus', 'searchDamageBonus'],
    remodel_attr: ['addRemodelAttr', 'searchRemodelAttr'],
    remodel_attr_level: ['addRemodelAttrLevel', 'searchRemodelAttrLevel'],
    four_damage: ['addFourDamage', 'searchFourDamage'],
    top_magic_defense: ['addTopMagicDefense', 'searchTopMagicDefense'],
    top_physical_defense: ['addTopPhysicalDefense', 'searchTopPhysicalDefense'],
    top_guard_resist_level: ['addTopGuardResistLevel', 'searchTopGuardResistLevel'],
    top_physical_defense_bonus: ['addTopPhysicalDefenseBonus', 'searchTopPhysicalDefenseBonus'],
    top_magic_defense_bonus: ['addTopMagicDefenseBonus', 'searchTopMagicDefenseBonus'],
    top_remodel_attr_level: ['addTopRemodelAttrLevel', 'searchTopRemodelAttrLevel'],
    top_four_symbol: ['addTopFourSymbol', 'searchTopFourSymbol'],
    helmet_physical_defense: ['addHelmetPhysicalDefense', 'searchHelmetPhysicalDefense'],
    helmet_magic_defense: ['addHelmetMagicDefense', 'searchHelmetMagicDefense'],
    helmet_constitution: ['addHelmetConstitution', 'searchHelmetConstitution'],
    helmet_physical_defense_bonus: ['addHelmetPhysicalDefenseBonus', 'searchHelmetPhysicalDefenseBonus'],
    helmet_magic_defense_bonus: ['addHelmetMagicDefenseBonus', 'searchHelmetMagicDefenseBonus'],
    helmet_remodel_attr: ['addHelmetRemodelAttr', 'searchHelmetRemodelAttr'],
    helmet_remodel_attr_level: ['addHelmetRemodelAttrLevel', 'searchHelmetRemodelAttrLevel'],
    helmet_four_symbol: ['addHelmetFourSymbol', 'searchHelmetFourSymbol'],
    glove_strength: ['addGloveStrength', 'searchGloveStrength'],
    glove_speed_resist_level: ['addGloveSpeedResistLevel', 'searchGloveSpeedResistLevel'],
    glove_damage_bonus: ['addGloveDamageBonus', 'searchGloveDamageBonus'],
    glove_crit_damage_level: ['addGloveCritDamageLevel', 'searchGloveCritDamageLevel'],
    glove_four_symbol: ['addGloveFourSymbol', 'searchGloveFourSymbol'],
    bottom_physical_defense: ['addBottomPhysicalDefense', 'searchBottomPhysicalDefense'],
    bottom_magic_defense: ['addBottomMagicDefense', 'searchBottomMagicDefense'],
    bottom_constitution: ['addBottomConstitution', 'searchBottomConstitution'],
    bottom_physical_defense_bonus: ['addBottomPhysicalDefenseBonus', 'searchBottomPhysicalDefenseBonus'],
    bottom_magic_defense_bonus: ['addBottomMagicDefenseBonus', 'searchBottomMagicDefenseBonus'],
    bottom_fairy_spell_level: ['addBottomFairySpellLevel', 'searchBottomFairySpellLevel'],
    bottom_four_symbol: ['addBottomFourSymbol', 'searchBottomFourSymbol'],
    shoe_evasion: ['addShoeEvasion', 'searchShoeEvasion'],
    shoe_bind_level: ['addShoeBindLevel', 'searchShoeBindLevel'],
    shoe_four_symbol: ['addShoeFourSymbol', 'searchShoeFourSymbol'],
    accessory_strength: ['addAccessoryStrength', 'searchAccessoryStrength'],
    enhance_level: ['addEnhanceLevel', 'searchEnhanceLevel'],
    open_holes: ['addOpenHoles', 'searchOpenHoles'],
    hole_status: ['addHoleStatus', 'searchHoleStatus'],
    prestige: ['addPrestige', 'searchPrestige'],
    old_prestige: ['addOldPrestige', 'searchOldPrestige'],
    inlay: ['addInlay', 'searchInlay'],
    creator: ['addCreator', 'searchCreator'],
    life: ['addLife', 'searchLife'],
    skill_attr_name: ['addSkillAttrName', 'searchSkillAttrName'],
    skill_attr_level: ['addSkillAttrLevel', 'searchSkillAttrLevel'],
    riyue_skill_level: ['addRiyueSkillLevel', 'searchRiyueSkillLevel'],
    base_hit: ['addBaseHit', 'searchBaseHit'],
    intelligence: ['addIntelligence', 'searchIntelligence'],
    yao_resist_level: ['addYaoResistLevel', 'searchYaoResistLevel'],
    stamina: ['addStamina', 'searchStamina'],
    agility: ['addAgility', 'searchAgility'],
    blood_bonus: ['addBloodBonus', 'searchBloodBonus'],
    xuanli_bonus: ['addXuanliBonus', 'searchXuanliBonus'],
    remodel_hit: ['addRemodelHit', 'searchRemodelHit'],
    ningshen_level: ['addNingshenLevel', 'searchNingshenLevel']
};

const yuanshenOptionSelectMap = {
    physical_attack_growth: ['yuanshenAddPhysicalAttackGrowth', 'yuanshenSearchPhysicalAttackGrowth'],
    magic_attack_growth: ['yuanshenAddMagicAttackGrowth', 'yuanshenSearchMagicAttackGrowth'],
    physical_defense_growth: ['yuanshenAddPhysicalDefenseGrowth', 'yuanshenSearchPhysicalDefenseGrowth'],
    magic_defense_growth: ['yuanshenAddMagicDefenseGrowth', 'yuanshenSearchMagicDefenseGrowth'],
    attack_match_growth: ['yuanshenAddAttackMatchGrowth', 'yuanshenSearchAttackMatchGrowth'],
    defense_match_growth: ['yuanshenAddDefenseMatchGrowth', 'yuanshenSearchDefenseMatchGrowth']
};

if (typeof yuanshenExtraAttributeFields !== 'undefined') {
    yuanshenExtraAttributeFields.forEach(fieldConfig => {
        optionFieldLabels.yuanshen[fieldConfig.field] = fieldConfig.label;
        yuanshenOptionSelectMap[fieldConfig.field] = [fieldConfig.addId, fieldConfig.searchId];
    });
}

const lingpoOptionSelectMap = {
    type: ['lingpoAddType', 'lingpoSearchType'],
    name: ['lingpoAddName', 'lingpoSearchName'],
    color: ['lingpoAddColor', 'lingpoSearchColor'],
    level: ['lingpoAddLevel', 'lingpoSearchLevel'],
    advanced: ['lingpoAddAdvanced', 'lingpoSearchAdvanced'],
    opened: ['lingpoAddOpened', 'lingpoSearchOpened']
};

const aoyiOptionSelectMap = {
    name: ['aoyiAddName', 'aoyiSearchName']
};

const lingshouOptionSelectMap = {
    type: ['lingshouAddType', 'lingshouSearchType'],
    grade: ['lingshouAddGrade', 'lingshouSearchGrade'],
    name: ['lingshouAddName', 'lingshouSearchName'],
    mutation: ['lingshouAddMutation', 'lingshouSearchMutation'],
    skill: [
        'lingshouAddSkill1', 'lingshouAddSkill2', 'lingshouAddSkill3', 'lingshouAddSkill4',
        'lingshouSearchSkill1', 'lingshouSearchSkill2', 'lingshouSearchSkill3', 'lingshouSearchSkill4'
    ],
    skill_level: [
        'lingshouAddSkillLevel1', 'lingshouAddSkillLevel2', 'lingshouAddSkillLevel3', 'lingshouAddSkillLevel4',
        'lingshouSearchSkillLevel1', 'lingshouSearchSkillLevel2', 'lingshouSearchSkillLevel3', 'lingshouSearchSkillLevel4'
    ]
};

const lingzhuOptionSelectMap = {
    name: ['lingzhuAddName', 'lingzhuSearchName'],
    color: ['lingzhuAddColor', 'lingzhuSearchColor'],
    type: ['lingzhuAddType', 'lingzhuSearchType']
};

const otherItemOptionSelectMap = {
    name: ['otherItemAddName', 'otherItemSearchName']
};

const partnerOptionSelectMap = {
    name: []
};

const loadedOptionModules = new Set();
const loadedOptionFields = new Set();
const yuanshenCoreOptionFields = [
    'name',
    'physical_attack_growth',
    'magic_attack_growth',
    'physical_defense_growth',
    'magic_defense_growth',
    'attack_match_growth',
    'defense_match_growth',
    'skill',
    'special'
];
const pageOptionModules = {
    equipment: 'equipment',
    yuanshen: 'yuanshen_core',
    lingpo: 'lingpo',
    aoyi: 'aoyi',
    lingshou: 'lingshou',
    lingzhu: 'lingzhu',
    otherItems: 'other_items',
    partners: 'partners',
    purchases: '',
    options: ''
};

function addUniqueValue(list, value) {
    if (value && !list.includes(value)) {
        list.push(value);
        list.sort();
    }
}

function parseOptionMeta(meta) {
    if (!meta) return {};
    try {
        return JSON.parse(meta);
    } catch {
        return {};
    }
}

function applyEquipmentOptionItem(item) {
    if (item.field === 'name') {
        const meta = parseOptionMeta(item.meta);
        const catalogItem = {
            name: item.value,
            level: Number(meta.level) || 0,
            job: meta.job || '通用',
            part: meta.part || ''
        };
        addUniqueValue(equipmentNames, item.value);
        equipmentByName.set(item.value, catalogItem);
        if (!equipmentCatalog.some(equipment => equipment.name === item.value)) {
            equipmentCatalog.push(catalogItem);
        }
        return;
    }

    (equipmentOptionSelectMap[item.field] || []).forEach(selectId => {
        addOptionToSelect(selectId, item.value);
    });
}

function applyYuanshenOptionItem(item) {
    if (item.field === 'name') {
        addUniqueValue(yuanshenNames, item.value);
        return;
    }
    if (item.field === 'skill') {
        addUniqueValue(yuanshenSkillOptions, item.value);
        addYuanshenPickerOption('yuanshenAddSkills', 'yuanshenAddSkillCount', item.value, 5);
        addYuanshenPickerOption('yuanshenSearchSkills', 'yuanshenSearchSkillCount', item.value);
        return;
    }
    if (item.field === 'special') {
        addUniqueValue(yuanshenSpecialOptions, item.value);
        addYuanshenPickerOption('yuanshenAddSpecials', 'yuanshenAddSpecialCount', item.value, 3, '特技', '选择特技');
        addYuanshenPickerOption('yuanshenSearchSpecials', 'yuanshenSearchSpecialCount', item.value, null, '特技', '选择特技');
        return;
    }

    (yuanshenOptionSelectMap[item.field] || []).forEach(selectId => {
        addOptionToSelect(selectId, item.value);
    });
}

function addYuanshenPickerOption(containerId, countId, value, maxSkills = null, itemLabel = '技能', emptyText = '选择技能') {
    const container = document.getElementById(containerId);
    if (!container) return;
    const exists = Array.from(container.querySelectorAll('input[type="checkbox"]'))
        .some(input => input.value === String(value));
    if (exists) return;
    const label = document.createElement('label');
    label.className = 'skill-option';
    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.value = String(value);
    checkbox.addEventListener('change', () => {
        updateYuanshenSkillPickerState(containerId, countId, maxSkills, itemLabel, emptyText);
    });
    const text = document.createElement('span');
    text.textContent = String(value);
    label.appendChild(checkbox);
    label.appendChild(text);
    container.appendChild(label);
    updateYuanshenSkillPickerState(containerId, countId, maxSkills, itemLabel, emptyText);
}

function pushYuanshenOption(items, field, value) {
    if (value !== undefined && value !== null && value !== '') {
        items.push({ module: 'yuanshen', field, value: String(value) });
    }
}

function applyLingpoOptionItem(item) {
    if (item.field === 'opened' && !['0', '1'].includes(String(item.value))) {
        return;
    }
    (lingpoOptionSelectMap[item.field] || []).forEach(selectId => {
        addOptionToSelect(selectId, item.value);
    });
}

function applyAoyiOptionItem(item) {
    (aoyiOptionSelectMap[item.field] || []).forEach(selectId => {
        addOptionToSelect(selectId, item.value);
    });
}

function getLingshouOptionDisplay(item) {
    const meta = parseOptionMeta(item.meta);
    if (item.field === 'name') {
        if (meta.type && meta.grade && typeof lingshouByName !== 'undefined') {
            lingshouByName.set(item.value, {
                type: meta.type,
                grade: meta.grade,
                name: item.value
            });
        }
        return {
            text: item.value,
            displayClass: typeof getLingshouGradeClass === 'function' ? getLingshouGradeClass(meta.grade) : ''
        };
    }
    if (item.field !== 'mutation') {
        return { text: item.value, displayClass: '' };
    }
    const mutation = typeof parseLingshouMutationValue === 'function'
        ? parseLingshouMutationValue(item.value)
        : { color: '', effect: item.value };
    return {
        text: mutation.color ? `${mutation.effect}（${mutation.color}）` : mutation.effect,
        displayClass: typeof getLingshouMutationClass === 'function' ? getLingshouMutationClass(mutation.color) : ''
    };
}

function applyLingshouOptionItem(item) {
    const display = getLingshouOptionDisplay(item);
    (lingshouOptionSelectMap[item.field] || []).forEach(selectId => {
        const select = document.getElementById(selectId);
        if (!select) return;
        const exists = Array.from(select.options).some(option => option.value === String(item.value));
        if (exists) return;
        const option = document.createElement('option');
        option.value = String(item.value);
        option.textContent = display.text;
        option.dataset.userOption = 'true';
        if (display.displayClass) {
            option.dataset.displayClass = display.displayClass;
        }
        select.appendChild(option);
    });
}

function applyOtherItemOptionItem(item) {
    (otherItemOptionSelectMap[item.field] || []).forEach(selectId => {
        addOptionToSelect(selectId, item.value);
    });
}

function applyLingzhuOptionItem(item) {
    (lingzhuOptionSelectMap[item.field] || []).forEach(selectId => {
        addOptionToSelect(selectId, item.value);
    });
}

function applyPartnerOptionItem(item) {
    (partnerOptionSelectMap[item.field] || []).forEach(selectId => {
        addOptionToSelect(selectId, item.value);
    });
}

function applyUserOptions(items) {
    items.forEach(item => {
        if (item.module === 'equipment') {
            applyEquipmentOptionItem(item);
        }
        if (item.module === 'yuanshen') {
            applyYuanshenOptionItem(item);
        }
        if (item.module === 'lingpo') {
            applyLingpoOptionItem(item);
        }
        if (item.module === 'aoyi') {
            applyAoyiOptionItem(item);
        }
        if (item.module === 'lingshou') {
            applyLingshouOptionItem(item);
        }
        if (item.module === 'lingzhu') {
            applyLingzhuOptionItem(item);
        }
        if (item.module === 'other_items') {
            applyOtherItemOptionItem(item);
        }
        if (item.module === 'partners') {
            applyPartnerOptionItem(item);
        }
    });
    refreshCustomSelects();
}

function optionExistsAsDefault(selectId, value) {
    const select = document.getElementById(selectId);
    if (!select || value === undefined || value === null) {
        return false;
    }
    const normalizedValue = typeof normalizeCustomSelectValue === 'function'
        ? normalizeCustomSelectValue(select, value)
        : String(value).trim();
    return Array.from(select.options).some(option => (
        option.value === normalizedValue
        && option.dataset.userOption !== 'true'
        && option.dataset.temporaryOption !== 'true'
    ));
}

function isBuiltInOptionItem(item) {
    const value = String(item.value ?? '').trim();
    if (!value) {
        return true;
    }

    if (item.module === 'equipment' && item.field === 'name') {
        return typeof defaultEquipmentNames !== 'undefined' && defaultEquipmentNames.has(value);
    }
    if (item.module === 'yuanshen' && item.field === 'name') {
        return typeof defaultYuanshenNames !== 'undefined' && defaultYuanshenNames.has(value);
    }
    if (item.module === 'aoyi' && item.field === 'name') {
        return typeof defaultAoyiNames !== 'undefined' && defaultAoyiNames.has(value);
    }
    if (item.module === 'aoyi' && item.field === 'skill') {
        return typeof aoyiSkillOptions !== 'undefined' && aoyiSkillOptions.includes(value);
    }
    if (item.module === 'lingshou') {
        return typeof defaultLingshouOptions !== 'undefined'
            && defaultLingshouOptions[item.field]
            && defaultLingshouOptions[item.field].has(value);
    }
    if (item.module === 'lingzhu') {
        return typeof defaultLingzhuOptions !== 'undefined'
            && defaultLingzhuOptions[item.field]
            && defaultLingzhuOptions[item.field].has(value);
    }

    const selectMap = {
        equipment: equipmentOptionSelectMap,
        yuanshen: yuanshenOptionSelectMap,
        lingpo: lingpoOptionSelectMap,
        aoyi: aoyiOptionSelectMap,
        lingshou: lingshouOptionSelectMap,
        lingzhu: lingzhuOptionSelectMap,
        other_items: otherItemOptionSelectMap,
        partners: partnerOptionSelectMap
    }[item.module] || {};
    const selectIds = selectMap[item.field] || [];
    return selectIds.some(selectId => optionExistsAsDefault(selectId, value));
}

async function loadUserOptions(module = '', field = '') {
    const params = new URLSearchParams();
    if (module) params.append('module', module);
    if (field) params.append('field', field);
    const url = params.toString() ? `/options/?${params.toString()}` : '/options/';
    const response = await fetch(url);
    if (!response.ok) {
        return [];
    }
    const items = await response.json();
    applyUserOptions(items);
    if (module) {
        loadedOptionModules.add(module);
    }
    if (module && field) {
        loadedOptionFields.add(`${module}:${field}`);
    }
    return items;
}

async function loadCoreYuanshenOptions() {
    if (window.DEMO_MODE_READY) {
        await window.DEMO_MODE_READY;
    }
    if (window.IS_DEMO_MODE) {
        return [];
    }
    const unloadedFields = yuanshenCoreOptionFields.filter(field => !loadedOptionFields.has(`yuanshen:${field}`));
    if (unloadedFields.length === 0) {
        return [];
    }
    const groups = await Promise.all(unloadedFields.map(field => loadUserOptions('yuanshen', field)));
    return groups.flat();
}

async function ensureOptionsForPage(page) {
    const module = pageOptionModules[page];
    if (!module) {
        return [];
    }
    if (module === 'yuanshen_core') {
        return loadCoreYuanshenOptions();
    }
    if (loadedOptionModules.has(module)) {
        return [];
    }
    return loadUserOptions(module);
}

async function saveOptionItems(items) {
    const filteredItems = items.filter(item => (
        item.value !== undefined
        && item.value !== null
        && String(item.value).trim() !== ''
        && !isBuiltInOptionItem(item)
    ));
    if (filteredItems.length === 0) {
        return [];
    }
    const response = await fetch('/options/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ items: filteredItems.map(item => ({ ...item, value: String(item.value) })) })
    });
    if (!response.ok) {
        return [];
    }
    const saved = await response.json();
    applyUserOptions(saved);
    return saved;
}

function pushEquipmentOption(items, field, value) {
    if (value !== undefined && value !== null && value !== '') {
        items.push({ module: 'equipment', field, value: String(value) });
    }
}

function saveEquipmentOptionsFromRecord(data) {
    const items = [];
    items.push({
        module: 'equipment',
        field: 'name',
        value: data.name,
        meta: JSON.stringify({ level: data.level, job: data.job, part: data.part })
    });
    [
        ['level', data.level],
        ['job', data.job],
        ['part', data.part],
        ['quality', data.quality],
        ['remodel_type', data.remodel_type],
        ['attack', data.attack_min],
        ['magic_attack', data.magic_attack_min],
        ['strength', data.strength_min],
        ['crit', data.crit_min],
        ['speed', data.speed_min],
        ['damage_bonus', data.damage_bonus],
        ['remodel_attr', data.remodel_attr],
        ['remodel_attr_level', data.remodel_attr_level],
        ['four_damage', data.four_damage],
        ['top_magic_defense', data.top_magic_defense],
        ['top_physical_defense', data.top_physical_defense],
        ['top_guard_resist_level', data.top_guard_resist_level],
        ['top_physical_defense_bonus', data.top_physical_defense_bonus],
        ['top_magic_defense_bonus', data.top_magic_defense_bonus],
        ['top_remodel_attr_level', data.top_remodel_attr_level],
        ['top_four_symbol', data.top_four_symbol],
        ['helmet_physical_defense', data.helmet_physical_defense],
        ['helmet_magic_defense', data.helmet_magic_defense],
        ['helmet_constitution', data.helmet_constitution],
        ['helmet_physical_defense_bonus', data.helmet_physical_defense_bonus],
        ['helmet_magic_defense_bonus', data.helmet_magic_defense_bonus],
        ['helmet_remodel_attr', data.helmet_remodel_attr],
        ['helmet_remodel_attr_level', data.helmet_remodel_attr_level],
        ['helmet_four_symbol', data.helmet_four_symbol],
        ['glove_strength', data.glove_strength],
        ['glove_speed_resist_level', data.glove_speed_resist_level],
        ['glove_damage_bonus', data.glove_damage_bonus],
        ['glove_crit_damage_level', data.glove_crit_damage_level],
        ['glove_four_symbol', data.glove_four_symbol],
        ['bottom_physical_defense', data.bottom_physical_defense],
        ['bottom_magic_defense', data.bottom_magic_defense],
        ['bottom_constitution', data.bottom_constitution],
        ['bottom_physical_defense_bonus', data.bottom_physical_defense_bonus],
        ['bottom_magic_defense_bonus', data.bottom_magic_defense_bonus],
        ['bottom_fairy_spell_level', data.bottom_fairy_spell_level],
        ['bottom_four_symbol', data.bottom_four_symbol],
        ['shoe_evasion', data.shoe_evasion],
        ['shoe_bind_level', data.shoe_bind_level],
        ['shoe_four_symbol', data.shoe_four_symbol],
        ['accessory_strength', data.accessory_strength],
        ['enhance_level', data.enhance_level],
        ['open_holes', data.open_holes],
        ['hole_status', data.hole_status],
        ['prestige', data.prestige],
        ['old_prestige', data.old_prestige],
        ['inlay', data.inlay],
        ['creator', data.creator],
        ['life', data.life],
        ['skill_attr_name', data.skill_attr_name],
        ['skill_attr_level', data.skill_attr_level],
        ['riyue_skill_level', data.riyue_skill_level],
        ['base_hit', data.base_hit],
        ['intelligence', data.intelligence],
        ['yao_resist_level', data.yao_resist_level],
        ['stamina', data.stamina],
        ['agility', data.agility],
        ['blood_bonus', data.blood_bonus],
        ['xuanli_bonus', data.xuanli_bonus],
        ['remodel_hit', data.remodel_hit],
        ['ningshen_level', data.ningshen_level]
    ].forEach(([field, value]) => pushEquipmentOption(items, field, value));
    saveOptionItems(items);
}

function saveYuanshenOptionsFromRecord(data) {
    const items = [{ module: 'yuanshen', field: 'name', value: data.name }];
    [
        'physical_attack_growth',
        'magic_attack_growth',
        'physical_defense_growth',
        'magic_defense_growth',
        'attack_match_growth',
        'defense_match_growth'
    ].forEach(field => {
        pushYuanshenOption(items, field, data[field]);
    });
    if (typeof yuanshenExtraAttributeFields !== 'undefined') {
        yuanshenExtraAttributeFields.forEach(fieldConfig => {
            pushYuanshenOption(items, fieldConfig.field, data[fieldConfig.field]);
        });
    }
    [data.skill_1, data.skill_2, data.skill_3, data.skill_4, data.skill_5].forEach(skill => {
        if (skill && !yuanshenSkillOptions.includes(skill)) {
            items.push({ module: 'yuanshen', field: 'skill', value: skill });
        }
    });
    [data.special_1, data.special_2, data.special_3].forEach(special => {
        if (special && !yuanshenSpecialOptions.includes(special)) {
            items.push({ module: 'yuanshen', field: 'special', value: special });
        }
    });
    saveOptionItems(items);
}

function saveLingpoOptionsFromRecord(data) {
    const items = [];
    ['type', 'name', 'color', 'level', 'advanced', 'opened'].forEach(field => {
        if (data[field] !== undefined && data[field] !== null && data[field] !== '') {
            items.push({ module: 'lingpo', field, value: String(data[field]) });
        }
    });
    saveOptionItems(items);
}

function saveAoyiOptionsFromRecord(data) {
    const items = [{ module: 'aoyi', field: 'name', value: data.name }];
    Array.from({ length: 15 }, (_, index) => data[`skill_${index + 1}`]).forEach(skill => {
        if (skill && !aoyiSkillOptions.includes(skill)) {
            items.push({ module: 'aoyi', field: 'skill', value: skill });
        }
    });
    saveOptionItems(items);
}

function saveLingshouOptionsFromRecord(data) {
    const items = [];
    items.push({
        module: 'lingshou',
        field: 'name',
        value: data.name,
        meta: JSON.stringify({ type: data.type, grade: data.grade })
    });
    [
        ['type', data.type],
        ['grade', data.grade],
        ['mutation', typeof formatLingshouMutationValue === 'function'
            ? formatLingshouMutationValue(data.mutation_color, data.mutation_effect)
            : `${data.mutation_color}|${data.mutation_effect}`]
    ].forEach(([field, value]) => {
        if (value !== undefined && value !== null && value !== '') {
            items.push({ module: 'lingshou', field, value: String(value) });
        }
    });
    for (let index = 1; index <= 4; index += 1) {
        const skill = data[`skill_${index}`];
        const level = data[`skill_level_${index}`];
        if (skill) {
            items.push({ module: 'lingshou', field: 'skill', value: skill });
        }
        if (level) {
            items.push({ module: 'lingshou', field: 'skill_level', value: String(level) });
        }
    }
    saveOptionItems(items);
}

function saveOtherItemOptionsFromRecord(data) {
    saveOptionItems([{ module: 'other_items', field: 'name', value: data.name }]);
}

function saveLingzhuOptionsFromRecord(data) {
    const items = [{ module: 'lingzhu', field: 'name', value: data.name }];
    if (data.color) {
        items.push({ module: 'lingzhu', field: 'color', value: data.color });
    }
    if (data.type) {
        items.push({ module: 'lingzhu', field: 'type', value: data.type });
    }
    saveOptionItems(items);
}

function savePartnerOptionsFromRecord(data) {
    saveOptionItems([{ module: 'partners', field: 'name', value: data.name }]);
}

function getOptionFieldLabel(item) {
    return optionFieldLabels[item.module]?.[item.field] || item.field;
}

function getOptionModuleLabel(module) {
    return {
        equipment: '装备',
        yuanshen: '元神',
        lingpo: '灵魄',
        aoyi: '奥义',
        lingshou: '灵兽',
        lingzhu: '灵珠',
        other_items: '物品',
        partners: '子女'
    }[module] || module;
}

async function loadOptionAdmin() {
    const module = document.getElementById('optionAdminModule').value;
    const result = document.getElementById('optionAdminResult');
    if (!module) {
        result.innerHTML = '<div class="empty-state">请选择一个模块后再刷新选项。全部选项很多，默认不一次性加载。</div>';
        return;
    }
    const url = module ? `/options/?module=${encodeURIComponent(module)}` : '/options/';
    try {
        const response = await fetch(url);
        const items = await response.json();
        if (!response.ok) {
            result.innerHTML = `<div class="error">加载失败: ${items.detail || '未知错误'}</div>`;
            return;
        }
        if (items.length === 0) {
            result.innerHTML = '<div class="empty-state">暂无用户新增选项</div>';
            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>模块</th>
                        <th>字段</th>
                        <th>选项</th>
                        <th>补充信息</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
        `;
        items.forEach(item => {
            const meta = parseOptionMeta(item.meta);
            const metaText = Object.keys(meta).length > 0
                ? Object.entries(meta).map(([key, value]) => `${key}: ${value}`).join('，')
                : '-';
            html += `
                <tr>
                    <td>${getOptionModuleLabel(item.module)}</td>
                    <td>${getOptionFieldLabel(item)}</td>
                    <td><strong>${item.value}</strong></td>
                    <td>${metaText}</td>
                    <td><button class="btn-danger" onclick="deleteOptionItem(${item.id})">删除</button></td>
                </tr>
            `;
        });
        html += '</tbody></table>';
        result.innerHTML = html;
    } catch (error) {
        result.innerHTML = `<div class="error">网络错误: ${error.message}</div>`;
    }
}

async function deleteOptionItem(id) {
    if (!await confirmAction('确定要删除这个下拉选项吗？已有价格记录不会被删除。')) {
        return;
    }
    try {
        const response = await fetch(`/options/${id}`, { method: 'DELETE' });
        if (response.ok) {
            showMessage('optionAdminMessage', '删除成功，刷新页面后下拉选项会完全同步', 'success');
            loadOptionAdmin();
        } else {
            const error = await response.json();
            showMessage('optionAdminMessage', `删除失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('optionAdminMessage', `网络错误: ${error.message}`, 'error');
    }
}

document.addEventListener('DOMContentLoaded', () => {
    ensureOptionsForPage('equipment');
    loadOptionAdmin();
});
