const PARTNERS_API = '/partners';

const partnerLevelExpByTargetLevel = {
    2: 60,
    3: 140,
    4: 240,
    5: 360,
    6: 500,
    7: 720,
    8: 980,
    9: 1280,
    10: 1620,
    11: 2000,
    12: 2420,
    13: 2880,
    14: 3380,
    15: 3920,
    16: 4500,
    17: 5600,
    18: 6800,
    19: 8100,
    20: 9500,
    21: 11000,
    22: 12600,
    23: 14520,
    24: 16560,
    25: 18720,
    26: 21000,
    27: 23400,
    28: 25920,
    29: 28560,
    30: 31320,
    31: 34200,
    32: 37200,
    33: 40320,
    34: 43560,
    35: 46920,
    36: 50400,
    37: 54000,
    38: 57720,
    39: 61560,
    40: 65520,
    41: 69600,
    42: 73800,
    43: 78120,
    44: 82560,
    45: 87120,
    46: 91800,
    47: 96600,
    48: 103400,
    49: 110400,
    50: 117600,
    51: 125000,
    52: 132600,
    53: 140400,
    54: 148400,
    55: 156600,
    56: 165000,
    57: 173600,
    58: 182400,
    59: 191400,
    60: 200600,
    61: 210000,
    62: 219600,
    63: 229400,
    64: 239400,
    65: 249600,
    66: 260000,
    67: 277200,
    68: 294800,
    69: 312800,
    70: 331200,
    71: 350000,
    72: 369200,
    73: 388800,
    74: 408800,
    75: 429200,
    76: 450000,
    77: 471200,
    78: 492800,
    79: 514800,
    80: 537200,
    81: 560000,
    82: 583200,
    83: 606800,
    84: 630800,
    85: 655200,
    86: 680000,
    87: 713800,
    88: 748200,
    89: 783200,
    90: 818800,
    91: 855000,
    92: 891800,
    93: 929200,
    94: 967200,
    95: 1005800,
    96: 1045000,
    97: 1094400,
    98: 1144600,
    99: 1195600,
    100: 1247400,
    101: 1300000,
    102: 1353400,
    103: 1407600,
    104: 1462600,
    105: 1518400,
    106: 1575000,
    107: 1632400,
    108: 1690600,
    109: 1749600,
    110: 1809400,
    111: 1870000,
    112: 1942500,
    113: 2016000,
    114: 2090500,
    115: 2166000,
    116: 2242500,
    117: 2320000,
    118: 2410200,
    119: 2501600,
    120: 2594200,
    121: 2688000,
    122: 2783000,
    123: 2928000,
    124: 3075000,
    125: 3224000,
    126: 3375000,
    127: 3528000,
    128: 3683000,
    129: 3840000,
    130: 3999000,
    131: 4160000,
    132: 4585000,
    133: 5016000,
    134: 5453000,
    135: 5896000,
    136: 6345000,
    137: 6800000,
    138: 7261000,
    139: 7728000,
    140: 8201000,
    141: 8680000,
    142: 9165000,
    143: 9656000,
    144: 10153000,
    145: 10656000,
    146: 11165000,
    147: 11680000,
    148: 12201000,
    149: 12728000,
    150: 13261000,
    151: 13800000,
    152: 14345000,
    153: 14896000,
    154: 15453000,
    155: 16016000
};

const partnerExpItems = {
    彩虹糖: { multiplier: 10 },
    棉花糖: { multiplier: 20 },
    波板糖: { multiplier: 40 },
    甜甜圈: { multiplier: 60 },
    儿童蛋糕: { multiplier: 100 }
};

const PARTNER_MARROW_COIN_COST_PER_TIME = 300000;
const PARTNER_ACTIVE_SKILL_EXP_PER_BOOK = 9.5;

const partnerActiveSkillOptions = {
    一星: ['雷光刃', '玄黄胄', '清晖洒', '缚灵吼', '裂地击', '紫电落', '冰魄盾', '冰柱震', '幻痛矢', '金铃震'],
    二星: ['御剑落', '三昧甲', '绿沼陷', '地裂突', '火山裂', '桂魄泉', '润物灵', '雷箭落', '灵光破'],
    三星: ['燃魂吼', '虎幻破', '破阵斩', '破魂铠', '浑天牢', '艮灵', '地裂突·坤', '噤声破', '夺魂狱', '火山裂·离', '解束咒', '惊惧', '软节拂', '广寒力', '乾魄', '雷箭落·震', '噬神箭', '灵光破·乾', '引魂铃']
};

const partnerActiveSkillExpByStar = {
    一星: {
        1: 1,
        2: 17,
        3: 49,
        4: 109,
        5: 229
    },
    二星: {
        1: 1,
        2: 30,
        3: 88,
        4: 197,
        5: 416
    },
    三星: {
        1: 1,
        2: 30,
        3: 88,
        4: 197,
        5: 416
    }
};

const partnerPassiveSkillOptions = {
    一星: ['蛊虫', '强体', '附骨', '震心', '炉鼎', '敢战', '破军', '速判', '良方'],
    二星: ['坚志', '聚念', '乘胜', '亢龙', '舌辩', '七宝', '击破', '借势', '齐心', '苦修', '八卦', '破邪', '龟甲', '明光', '不染'],
    三星: ['同心', '复用', '勘破', '锋刃', '蓄谋', '雏凤', '奇门', '翔龙', '藤甲', '蛮勇', '奔雷', '协力', '五鬼', '金蚕', '立言', '连营', '再造', '结丹', '魂蛊', '连斩']
};

const partnerPassiveSkillExpByStar = {
    一星: { 0: 0, 1: 300, 2: 690, 3: 1200, 4: 1860, 5: 2700, 6: 3740, 7: 5050, 8: 6680, 9: 8860, 10: 11700 },
    二星: { 0: 0, 1: 300, 2: 700, 3: 1230, 4: 1960, 5: 3000, 6: 4500, 7: 6450, 8: 9000, 9: 12300, 10: 16800 },
    三星: { 0: 0, 1: 600, 2: 1400, 3: 2600, 4: 4100, 5: 6000, 6: 8410, 7: 11780, 8: 16510, 9: 23130, 10: 32990 }
};

const partnerPassiveOpenCosts = {
    一星: { technique: 0, coins: 0 },
    二星: { technique: 6, coins: 5000000 },
    三星: { technique: 20, coins: 10000000 }
};

const partnerPassiveFreeOpenSkills = new Set(['齐心', '同心']);

const partnerPassiveClassCosts = {
    一星: {
        normal: { ink: 1, fineInk: 0, coins: 570000 },
        deep: { ink: 3, fineInk: 0, coins: 570000 }
    },
    二星: {
        normal: { ink: 3, fineInk: 0, coins: 950000 },
        deep: { ink: 0, fineInk: 2, coins: 950000 }
    },
    三星: {
        normal: { ink: 0, fineInk: 3, coins: 1900000 },
        deep: { ink: 0, fineInk: 7, coins: 1900000 }
    }
};

function getPartnerCostInputIds() {
    return [
        'partnerLevelItemPrice',
        'partnerMarrowPillPrice',
        'partnerInkPrice',
        'partnerFineInkPrice',
        'partnerTechniquePrice',
        'partnerSummaryLevelCost',
        'partnerSummaryMarrowCost',
        'partnerAddLevelCost',
        'partnerAddMarrowCost',
        'partnerAddActiveSkillCost',
        'partnerAddPassiveSkillCost',
        'partnerPassiveOpenCost',
        'partnerPassiveClassCost',
        'partnerAddTotalCost',
        'partnerDiscountedTotalCost'
    ];
}

function getPartnerComponentCostInputIds() {
    return [
        'partnerAddLevelCost',
        'partnerAddMarrowCost',
        'partnerAddActiveSkillCost',
        'partnerAddPassiveSkillCost'
    ];
}

function normalizePartnerCostInput(input) {
    input.value = input.value.replace(/\D/g, '').slice(0, 11);
    if (Number(input.value) > MAX_PRICE) {
        input.value = String(MAX_PRICE);
    }
    updatePartnerPriceInputClass(input);
}

function updatePartnerPriceInputClass(input) {
    input.classList.remove(...priceClasses);
    if (input.value) {
        input.classList.add(getPriceClass(Number(input.value)));
    }
}

function readPartnerCost(id) {
    const value = document.getElementById(id).value;
    return value ? Number(value) : 0;
}

function getPartnerSavedPrice(key) {
    return localStorage.getItem(`partnerPrice:${key}`) || '';
}

function savePartnerPrice(key, value) {
    if (value) {
        localStorage.setItem(`partnerPrice:${key}`, value);
    }
}

function fillPartnerInputFromSavedPrice(input, key) {
    const saved = getPartnerSavedPrice(key);
    if (saved && !input.value) {
        input.value = saved;
        normalizePartnerCostInput(input);
    }
}

function replacePartnerInputFromSavedPrice(input, keys) {
    const saved = keys.map(getPartnerSavedPrice).find(Boolean) || '';
    input.value = saved;
    normalizePartnerCostInput(input);
}

function readPartnerInteger(id) {
    const value = document.getElementById(id).value;
    return value ? parseInt(value, 10) : 0;
}

function readPartnerStartLevel() {
    return readPartnerInteger('partnerLevelStart') || 1;
}

function getPartnerUnitExp(level) {
    return level * 10;
}

function normalizePartnerExpItemName(itemName) {
    if (partnerExpItems[itemName]) {
        return itemName;
    }
    return Object.keys(partnerExpItems).find(name => name.includes(itemName) || itemName.includes(name)) || itemName;
}

function calculatePartnerLevelItemCount(startLevel, targetLevel, itemName) {
    const item = partnerExpItems[normalizePartnerExpItemName(itemName)];
    if (!item || !startLevel || !targetLevel || targetLevel <= startLevel) {
        return null;
    }

    let currentLevel = startLevel;
    let currentExp = 0;
    let count = 0;
    while (currentLevel < targetLevel) {
        const requiredExp = partnerLevelExpByTargetLevel[currentLevel + 1];
        if (!requiredExp) {
            return null;
        }
        currentExp += getPartnerUnitExp(currentLevel) * item.multiplier;
        count += 1;
        while (currentLevel < targetLevel && currentExp >= partnerLevelExpByTargetLevel[currentLevel + 1]) {
            currentExp -= partnerLevelExpByTargetLevel[currentLevel + 1];
            currentLevel += 1;
        }
    }
    return count;
}

function updatePartnerLevelCost() {
    const startLevel = readPartnerStartLevel();
    const targetLevel = readPartnerInteger('partnerLevelTarget');
    const itemName = document.getElementById('partnerLevelItem').value;
    const itemPrice = readPartnerCost('partnerLevelItemPrice');
    const countInput = document.getElementById('partnerLevelItemCount');
    const levelCostInput = document.getElementById('partnerAddLevelCost');
    const itemCount = calculatePartnerLevelItemCount(startLevel, targetLevel, itemName);

    if (itemCount === null) {
        countInput.value = '';
        return;
    }

    countInput.value = String(itemCount);
    levelCostInput.value = String(Math.min(itemCount * itemPrice, MAX_PRICE));
    normalizePartnerCostInput(levelCostInput);
    updatePartnerTotalCost();
}

function fillPartnerLevelItemPrice() {
    const itemName = document.getElementById('partnerLevelItem').value;
    const input = document.getElementById('partnerLevelItemPrice');
    if (!itemName) {
        input.value = '';
        updatePartnerPriceInputClass(input);
        updatePartnerLevelCost();
        return;
    }
    replacePartnerInputFromSavedPrice(input, [`levelItem:${itemName}`]);
    updatePartnerLevelCost();
}

function updatePartnerMarrowCost() {
    const countText = document.getElementById('partnerMarrowRange').value;
    const pillPrice = readPartnerCost('partnerMarrowPillPrice');
    const countInput = document.getElementById('partnerMarrowCount');
    const marrowCostInput = document.getElementById('partnerAddMarrowCost');
    if (countText === '') {
        countInput.value = '';
        return;
    }

    const count = Number(countText);
    countInput.value = String(count);
    marrowCostInput.value = String(Math.min(count * (pillPrice + PARTNER_MARROW_COIN_COST_PER_TIME), MAX_PRICE));
    normalizePartnerCostInput(marrowCostInput);
    updatePartnerTotalCost();
}

function savePartnerStaticItemPrice(id) {
    const savedPriceKeys = {
        partnerMarrowPillPrice: 'marrowPill',
        partnerInkPrice: 'ink',
        partnerFineInkPrice: 'fineInk',
        partnerTechniquePrice: 'technique'
    };
    if (id === 'partnerLevelItemPrice') {
        const levelItem = document.getElementById('partnerLevelItem').value;
        if (levelItem) {
            savePartnerPrice(`levelItem:${levelItem}`, document.getElementById(id).value);
        }
        return;
    }
    if (savedPriceKeys[id]) {
        savePartnerPrice(savedPriceKeys[id], document.getElementById(id).value);
    }
}

function restorePartnerStaticItemPrices() {
    fillPartnerInputFromSavedPrice(document.getElementById('partnerMarrowPillPrice'), 'marrowPill');
    fillPartnerInputFromSavedPrice(document.getElementById('partnerInkPrice'), 'ink');
    fillPartnerInputFromSavedPrice(document.getElementById('partnerFineInkPrice'), 'fineInk');
    fillPartnerInputFromSavedPrice(document.getElementById('partnerTechniquePrice'), 'technique');
}

function getPartnerActiveSkillRowHtml(index) {
    return `
        <div class="partner-active-skill-row" data-active-skill-index="${index}">
            <div class="form-group">
                <label>技能星级</label>
                <select class="partner-active-star">
                    <option value="">选择星级</option>
                    <option value="一星">一星</option>
                    <option value="二星">二星</option>
                    <option value="三星">三星</option>
                </select>
            </div>
            <div class="form-group">
                <label>主动技能</label>
                <select class="partner-active-name">
                    <option value="">先选择星级</option>
                </select>
            </div>
            <div class="form-group">
                <label>目标等级</label>
                <select class="partner-active-target-level">
                    <option value="">选择等级</option>
                    <option value="1">1级</option>
                    <option value="2">2级</option>
                    <option value="3">3级</option>
                    <option value="4">4级</option>
                    <option value="5">5级</option>
                </select>
            </div>
            <div class="form-group">
                <label>技能书单价</label>
                <input type="text" class="partner-active-book-price" placeholder="输入单本价格" inputmode="numeric" maxlength="11">
            </div>
            <div class="form-group">
                <label>所需技能书数量</label>
                <input type="text" class="partner-active-book-count" placeholder="自动计算" readonly>
            </div>
            <div class="form-group">
                <label>该技能成本</label>
                <input type="text" class="partner-active-cost" placeholder="自动计算" readonly>
            </div>
            <div class="form-group">
                <label>操作</label>
                <button type="button" class="btn-danger" onclick="removePartnerActiveSkillRow(this)">删除</button>
            </div>
        </div>
    `;
}

function populatePartnerActiveSkillNames(row) {
    const star = row.querySelector('.partner-active-star').value;
    const nameSelect = row.querySelector('.partner-active-name');
    const priceInput = row.querySelector('.partner-active-book-price');
    nameSelect.innerHTML = '<option value="">选择主动技能</option>';
    (partnerActiveSkillOptions[star] || []).forEach(name => {
        const option = document.createElement('option');
        option.value = name;
        option.textContent = name;
        nameSelect.appendChild(option);
    });
    priceInput.value = '';
    updatePartnerPriceInputClass(priceInput);
    refreshCustomSelect(nameSelect);
}

function getPartnerActiveBookPriceKey(row) {
    const star = row.querySelector('.partner-active-star').value;
    const skillName = row.querySelector('.partner-active-name').value;
    return star && skillName ? `activeBook:${star}:${skillName}` : '';
}

function fillPartnerActiveBookPrice(row) {
    const skillName = row.querySelector('.partner-active-name').value;
    const input = row.querySelector('.partner-active-book-price');
    const key = getPartnerActiveBookPriceKey(row);
    if (!key) {
        input.value = '';
        updatePartnerPriceInputClass(input);
        updatePartnerActiveSkillCost();
        return;
    }
    replacePartnerInputFromSavedPrice(input, [key, `activeBook:${skillName}`]);
    updatePartnerActiveSkillCost();
}

function savePartnerActiveBookPrice(row) {
    const input = row.querySelector('.partner-active-book-price');
    const key = getPartnerActiveBookPriceKey(row);
    normalizePartnerMoneyTextInput(input);
    if (key) {
        savePartnerPrice(key, input.value);
    }
}

function normalizePartnerMoneyTextInput(input) {
    input.value = input.value.replace(/\D/g, '').slice(0, 11);
    if (Number(input.value) > MAX_PRICE) {
        input.value = String(MAX_PRICE);
    }
    updatePartnerPriceInputClass(input);
}

function calculatePartnerActiveSkillRow(row) {
    const star = row.querySelector('.partner-active-star').value;
    const targetLevel = Number(row.querySelector('.partner-active-target-level').value);
    const bookPriceInput = row.querySelector('.partner-active-book-price');
    const bookCountInput = row.querySelector('.partner-active-book-count');
    const costInput = row.querySelector('.partner-active-cost');
    normalizePartnerMoneyTextInput(bookPriceInput);

    const targetExp = partnerActiveSkillExpByStar[star]?.[targetLevel];
    if (!targetExp) {
        bookCountInput.value = '';
        costInput.value = '';
        return 0;
    }

    const bookCount = Math.ceil(targetExp / PARTNER_ACTIVE_SKILL_EXP_PER_BOOK);
    const cost = bookCount * Number(bookPriceInput.value || 0);
    bookCountInput.value = String(bookCount);
    costInput.value = String(Math.min(cost, MAX_PRICE));
    updatePartnerPriceInputClass(costInput);
    return Number(costInput.value || 0);
}

function updatePartnerActiveSkillCost() {
    const total = Array.from(document.querySelectorAll('.partner-active-skill-row'))
        .map(calculatePartnerActiveSkillRow)
        .reduce((sum, cost) => sum + cost, 0);
    const activeSkillCostInput = document.getElementById('partnerAddActiveSkillCost');
    activeSkillCostInput.value = total ? String(Math.min(total, MAX_PRICE)) : activeSkillCostInput.value;
    normalizePartnerCostInput(activeSkillCostInput);
    updatePartnerTotalCost();
}

function bindPartnerActiveSkillRow(row) {
    row.querySelector('.partner-active-star').addEventListener('change', () => {
        populatePartnerActiveSkillNames(row);
        updatePartnerActiveSkillCost();
    });
    row.querySelector('.partner-active-name').addEventListener('change', () => fillPartnerActiveBookPrice(row));
    row.querySelector('.partner-active-target-level').addEventListener('change', updatePartnerActiveSkillCost);
    row.querySelector('.partner-active-book-price').addEventListener('input', () => {
        savePartnerActiveBookPrice(row);
        updatePartnerActiveSkillCost();
    });
}

function addPartnerActiveSkillRow() {
    const container = document.getElementById('partnerActiveSkillRows');
    const index = container.querySelectorAll('.partner-active-skill-row').length + 1;
    container.insertAdjacentHTML('beforeend', getPartnerActiveSkillRowHtml(index));
    const row = container.lastElementChild;
    bindPartnerActiveSkillRow(row);
    row.querySelectorAll('select').forEach(enhanceCustomSelect);
}

function removePartnerActiveSkillRow(button) {
    button.closest('.partner-active-skill-row').remove();
    updatePartnerActiveSkillCost();
}

function getPartnerPassiveSkillRowHtml(index) {
    return `
        <div class="form-row partner-passive-skill-row" data-passive-skill-index="${index}">
            <div class="form-group">
                <label>技能星级</label>
                <select class="partner-passive-star">
                    <option value="">选择星级</option>
                    <option value="一星">一星</option>
                    <option value="二星">二星</option>
                    <option value="三星">三星</option>
                </select>
            </div>
            <div class="form-group">
                <label>被动技能</label>
                <select class="partner-passive-name">
                    <option value="">先选择星级</option>
                </select>
            </div>
            <div class="form-group">
                <label>目标等级</label>
                <select class="partner-passive-target-level">
                    <option value="">选择等级</option>
                    <option value="1">1级</option>
                    <option value="2">2级</option>
                    <option value="3">3级</option>
                    <option value="4">4级</option>
                    <option value="5">5级</option>
                    <option value="6">6级</option>
                    <option value="7">7级</option>
                    <option value="8">8级</option>
                    <option value="9">9级</option>
                    <option value="10">10级</option>
                </select>
            </div>
            <div class="form-group">
                <label>普通课次数</label>
                <input type="text" class="partner-passive-normal-count" placeholder="自动计算" readonly>
            </div>
            <div class="form-group">
                <label>深度课次数</label>
                <input type="text" class="partner-passive-deep-count" placeholder="自动计算" readonly>
            </div>
            <div class="form-group">
                <label>开课成本</label>
                <input type="text" class="partner-passive-open-cost" placeholder="自动计算" readonly>
            </div>
            <div class="form-group">
                <label>上课成本</label>
                <input type="text" class="partner-passive-class-cost" placeholder="自动计算" readonly>
            </div>
            <div class="form-group">
                <label>该技能总成本</label>
                <input type="text" class="partner-passive-cost" placeholder="自动计算" readonly>
            </div>
            <div class="form-group">
                <label>操作</label>
                <button type="button" class="btn-danger" onclick="removePartnerPassiveSkillRow(this)">删除</button>
            </div>
        </div>
    `;
}

function populatePartnerPassiveSkillNames(row) {
    const star = row.querySelector('.partner-passive-star').value;
    const nameSelect = row.querySelector('.partner-passive-name');
    nameSelect.innerHTML = '<option value="">选择被动技能</option>';
    (partnerPassiveSkillOptions[star] || []).forEach(name => {
        const option = document.createElement('option');
        option.value = name;
        option.textContent = name;
        nameSelect.appendChild(option);
    });
    refreshCustomSelect(nameSelect);
}

function getPartnerClassCost(costRule) {
    return costRule.ink * readPartnerCost('partnerInkPrice')
        + costRule.fineInk * readPartnerCost('partnerFineInkPrice')
        + costRule.coins;
}

function getPartnerPassiveOpenCost(star, skillName) {
    if (partnerPassiveFreeOpenSkills.has(skillName)) {
        return 0;
    }
    const openRule = partnerPassiveOpenCosts[star];
    if (!openRule) return 0;
    return openRule.technique * readPartnerCost('partnerTechniquePrice') + openRule.coins;
}

function calculatePartnerPassiveSkillRow(row) {
    const star = row.querySelector('.partner-passive-star').value;
    const skillName = row.querySelector('.partner-passive-name').value;
    const targetLevel = Number(row.querySelector('.partner-passive-target-level').value);
    const normalCountInput = row.querySelector('.partner-passive-normal-count');
    const deepCountInput = row.querySelector('.partner-passive-deep-count');
    const openCostInput = row.querySelector('.partner-passive-open-cost');
    const classCostInput = row.querySelector('.partner-passive-class-cost');
    const costInput = row.querySelector('.partner-passive-cost');
    const targetExp = partnerPassiveSkillExpByStar[star]?.[targetLevel];
    const hasMaterialPrices = readPartnerCost('partnerInkPrice') > 0
        || readPartnerCost('partnerFineInkPrice') > 0
        || readPartnerCost('partnerTechniquePrice') > 0;
    if (row.dataset.preserveImportedCost === 'true' && !hasMaterialPrices && (openCostInput.value || classCostInput.value || costInput.value)) {
        updatePartnerPriceInputClass(openCostInput);
        updatePartnerPriceInputClass(classCostInput);
        updatePartnerPriceInputClass(costInput);
        return Number(costInput.value || 0);
    }
    if (!targetExp) {
        normalCountInput.value = '';
        deepCountInput.value = '';
        openCostInput.value = '';
        classCostInput.value = '';
        costInput.value = '';
        updatePartnerPriceInputClass(openCostInput);
        updatePartnerPriceInputClass(classCostInput);
        updatePartnerPriceInputClass(costInput);
        return 0;
    }

    const levelFiveExp = partnerPassiveSkillExpByStar[star][5];
    const normalExp = Math.min(targetExp, levelFiveExp);
    const deepExp = Math.max(targetExp - levelFiveExp, 0);
    const normalCount = Math.floor(normalExp / 300);
    const deepCount = Math.floor(deepExp / 600);
    const openCost = getPartnerPassiveOpenCost(star, skillName);
    const normalCost = normalCount * getPartnerClassCost(partnerPassiveClassCosts[star].normal);
    const deepCost = deepCount * getPartnerClassCost(partnerPassiveClassCosts[star].deep);
    const classCost = normalCost + deepCost;
    const total = Math.min(openCost + classCost, MAX_PRICE);
    normalCountInput.value = String(normalCount);
    deepCountInput.value = String(deepCount);
    openCostInput.value = String(Math.min(openCost, MAX_PRICE));
    classCostInput.value = String(Math.min(classCost, MAX_PRICE));
    costInput.value = String(total);
    updatePartnerPriceInputClass(openCostInput);
    updatePartnerPriceInputClass(classCostInput);
    updatePartnerPriceInputClass(costInput);
    return Number(total || 0);
}

function updatePartnerPassiveSkillCost() {
    ['partnerInkPrice', 'partnerFineInkPrice', 'partnerTechniquePrice'].forEach(id => {
        normalizePartnerCostInput(document.getElementById(id));
    });
    const rows = Array.from(document.querySelectorAll('.partner-passive-skill-row'));
    const total = rows.map(calculatePartnerPassiveSkillRow).reduce((sum, cost) => sum + cost, 0);
    const openTotal = rows
        .map(row => Number(row.querySelector('.partner-passive-open-cost').value || 0))
        .reduce((sum, cost) => sum + cost, 0);
    const classTotal = rows
        .map(row => Number(row.querySelector('.partner-passive-class-cost').value || 0))
        .reduce((sum, cost) => sum + cost, 0);
    const passiveSkillCostInput = document.getElementById('partnerAddPassiveSkillCost');
    const passiveOpenCostInput = document.getElementById('partnerPassiveOpenCost');
    const passiveClassCostInput = document.getElementById('partnerPassiveClassCost');
    passiveSkillCostInput.value = total ? String(Math.min(total, MAX_PRICE)) : passiveSkillCostInput.value;
    passiveOpenCostInput.value = openTotal ? String(Math.min(openTotal, MAX_PRICE)) : '';
    passiveClassCostInput.value = classTotal ? String(Math.min(classTotal, MAX_PRICE)) : '';
    normalizePartnerCostInput(passiveSkillCostInput);
    normalizePartnerCostInput(passiveOpenCostInput);
    normalizePartnerCostInput(passiveClassCostInput);
    updatePartnerTotalCost();
}

function clearPartnerPassiveImportedPreserve(row) {
    delete row.dataset.preserveImportedCost;
}

function clearAllPartnerPassiveImportedPreserve() {
    document.querySelectorAll('.partner-passive-skill-row').forEach(clearPartnerPassiveImportedPreserve);
}

function bindPartnerPassiveSkillRow(row) {
    row.querySelector('.partner-passive-star').addEventListener('change', () => {
        clearPartnerPassiveImportedPreserve(row);
        populatePartnerPassiveSkillNames(row);
        updatePartnerPassiveSkillCost();
    });
    row.querySelector('.partner-passive-name').addEventListener('change', () => {
        clearPartnerPassiveImportedPreserve(row);
        updatePartnerPassiveSkillCost();
    });
    row.querySelector('.partner-passive-target-level').addEventListener('change', () => {
        clearPartnerPassiveImportedPreserve(row);
        updatePartnerPassiveSkillCost();
    });
}

function addPartnerPassiveSkillRow() {
    const container = document.getElementById('partnerPassiveSkillRows');
    const index = container.querySelectorAll('.partner-passive-skill-row').length + 1;
    container.insertAdjacentHTML('beforeend', getPartnerPassiveSkillRowHtml(index));
    const row = container.lastElementChild;
    bindPartnerPassiveSkillRow(row);
    row.querySelectorAll('select').forEach(enhanceCustomSelect);
}

function removePartnerPassiveSkillRow(button) {
    button.closest('.partner-passive-skill-row').remove();
    updatePartnerPassiveSkillCost();
}

function updatePartnerTotalCost() {
    const totalInput = document.getElementById('partnerAddTotalCost');
    const summaryLevelCostInput = document.getElementById('partnerSummaryLevelCost');
    const summaryMarrowCostInput = document.getElementById('partnerSummaryMarrowCost');
    summaryLevelCostInput.value = document.getElementById('partnerAddLevelCost').value;
    summaryMarrowCostInput.value = document.getElementById('partnerAddMarrowCost').value;
    normalizePartnerCostInput(summaryLevelCostInput);
    normalizePartnerCostInput(summaryMarrowCostInput);
    const total = getPartnerComponentCostInputIds()
        .map(readPartnerCost)
        .reduce((sum, value) => sum + value, 0);
    totalInput.value = String(Math.min(total, MAX_PRICE));
    normalizePartnerCostInput(totalInput);
    updatePartnerDiscountedTotalCost();
}

function readPartnerDiscountRate() {
    const input = document.getElementById('partnerDiscount');
    input.value = input.value.replace(/[^\d.]/g, '').replace(/(\..*)\./g, '$1').slice(0, 4);
    if (!input.value) {
        return 1;
    }
    const value = Number(input.value);
    if (!Number.isFinite(value) || value <= 0) {
        return 1;
    }
    return value > 1 ? value / 10 : value;
}

function updatePartnerDiscountedTotalCost() {
    const input = document.getElementById('partnerDiscountedTotalCost');
    const discounted = Math.floor(readPartnerCost('partnerAddTotalCost') * readPartnerDiscountRate());
    input.value = discounted ? String(Math.min(discounted, MAX_PRICE)) : '';
    normalizePartnerCostInput(input);
}

function resetPartnerCostInputClasses() {
    getPartnerCostInputIds().forEach(id => {
        const input = document.getElementById(id);
        input.classList.remove(...priceClasses);
    });
    document.querySelectorAll('.partner-active-book-price, .partner-active-cost, .partner-passive-open-cost, .partner-passive-class-cost, .partner-passive-cost').forEach(input => {
        input.classList.remove(...priceClasses);
    });
}

function buildPartnerSummary(item) {
    return [
        `等级成本: ${formatPrice(item.level_cost)}`,
        `洗髓成本: ${formatPrice(item.marrow_cost)}`,
        `主动技能成本: ${formatPrice(item.active_skill_cost)}`,
        `被动技能成本: ${formatPrice(item.passive_skill_cost)}`,
        item.note ? `备注: ${item.note}` : ''
    ].filter(Boolean).join('，');
}

function formatPartnerLevelDetail(item) {
    const detail = parsePartnerDetail(item.level_detail);
    if (!detail) return '-';
    return `${detail.start_level || 1}级到${detail.target_level || '-'}级，${detail.item_name || '-'} x ${detail.item_count || 0}，单价${formatPrice(detail.item_price || 0)}`;
}

function formatPartnerMarrowDetail(item) {
    const detail = parsePartnerDetail(item.marrow_detail);
    if (!detail) return '-';
    return `${detail.range || '-'}，${detail.count || 0}次，洗髓丹${formatPrice(detail.pill_price || 0)}`;
}

function formatPartnerSkillDetails(detailText, type) {
    const details = parsePartnerDetail(detailText);
    if (!Array.isArray(details) || details.length === 0) return '-';
    return details.map(detail => {
        if (type === 'active') {
            return `${detail.star || '-'} ${detail.name || '-'} ${detail.target_level || '-'}级，${detail.book_count || 0}本，${formatPrice(detail.cost || 0)}`;
        }
        return `${detail.star || '-'} ${detail.name || '-'} ${detail.target_level || '-'}级，开课${formatPrice(detail.open_cost || 0)}，上课${formatPrice(detail.class_cost || 0)}`;
    }).join('<br>');
}

function stringifyPartnerDetail(detail) {
    return JSON.stringify(detail);
}

function parsePartnerDetail(detail) {
    if (!detail) return null;
    try {
        return JSON.parse(detail);
    } catch {
        return null;
    }
}

function collectPartnerLevelDetail() {
    return {
        start_level: readPartnerStartLevel(),
        target_level: readPartnerInteger('partnerLevelTarget'),
        item_name: document.getElementById('partnerLevelItem').value,
        item_price: readPartnerCost('partnerLevelItemPrice'),
        item_count: Number(document.getElementById('partnerLevelItemCount').value || 0),
        cost: readPartnerCost('partnerAddLevelCost')
    };
}

function collectPartnerMarrowDetail() {
    const rangeSelect = document.getElementById('partnerMarrowRange');
    return {
        range: rangeSelect.options[rangeSelect.selectedIndex]?.textContent || '',
        count: Number(document.getElementById('partnerMarrowCount').value || 0),
        pill_price: readPartnerCost('partnerMarrowPillPrice'),
        cost: readPartnerCost('partnerAddMarrowCost')
    };
}

function collectPartnerActiveSkillDetails() {
    return Array.from(document.querySelectorAll('.partner-active-skill-row')).map(row => ({
        star: row.querySelector('.partner-active-star').value,
        name: row.querySelector('.partner-active-name').value,
        target_level: Number(row.querySelector('.partner-active-target-level').value || 0),
        book_price: Number(row.querySelector('.partner-active-book-price').value || 0),
        book_count: Number(row.querySelector('.partner-active-book-count').value || 0),
        cost: Number(row.querySelector('.partner-active-cost').value || 0)
    })).filter(item => item.star || item.name || item.target_level || item.book_price || item.cost);
}

function collectPartnerPassiveSkillDetails() {
    return Array.from(document.querySelectorAll('.partner-passive-skill-row')).map(row => ({
        star: row.querySelector('.partner-passive-star').value,
        name: row.querySelector('.partner-passive-name').value,
        target_level: Number(row.querySelector('.partner-passive-target-level').value || 0),
        ink_price: readPartnerCost('partnerInkPrice'),
        fine_ink_price: readPartnerCost('partnerFineInkPrice'),
        technique_price: readPartnerCost('partnerTechniquePrice'),
        normal_count: Number(row.querySelector('.partner-passive-normal-count').value || 0),
        deep_count: Number(row.querySelector('.partner-passive-deep-count').value || 0),
        open_cost: Number(row.querySelector('.partner-passive-open-cost').value || 0),
        class_cost: Number(row.querySelector('.partner-passive-class-cost').value || 0),
        cost: Number(row.querySelector('.partner-passive-cost').value || 0)
    })).filter(item => item.star || item.name || item.target_level || item.cost);
}

async function deletePartner(id, button) {
    if (!await confirmAction('确定要删除这条子女成本记录吗？')) return;
    try {
        const response = await fetch(`${PARTNERS_API}/${id}`, { method: 'DELETE' });
        if (response.ok) {
            button.closest('tr').remove();
            showMessage('partnerSearchMessage', '删除成功', 'success');
        } else {
            const error = await response.json();
            showMessage('partnerSearchMessage', `删除失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('partnerSearchMessage', `网络错误: ${error.message}`, 'error');
    }
}

function setPartnerSelectValue(select, value) {
    if (!select || value === undefined || value === null) return;
    const text = Array.from(select.options).find(option => option.value === String(value))?.textContent || String(value);
    if (typeof setSelectCustomValue === 'function') {
        setSelectCustomValue(select, String(value), text);
    } else {
        select.value = String(value);
    }
    if (typeof refreshCustomSelect === 'function') {
        refreshCustomSelect(select);
    }
}

function refreshPartnerDynamicCostInputClasses() {
    document.querySelectorAll([
        '.partner-active-book-price',
        '.partner-active-cost',
        '.partner-passive-open-cost',
        '.partner-passive-class-cost',
        '.partner-passive-cost'
    ].join(',')).forEach(input => updatePartnerPriceInputClass(input));
}

function inferPartnerPassiveMaterialPrices(passiveDetails) {
    const inferred = {};
    passiveDetails.forEach(detail => {
        const star = detail.star;
        if (!partnerPassiveOpenCosts[star] || !partnerPassiveClassCosts[star]) return;

        const skillName = detail.name;
        const openCost = Number(detail.open_cost || 0);
        const techniqueCount = partnerPassiveOpenCosts[star].technique;
        if (!partnerPassiveFreeOpenSkills.has(skillName) && !inferred.technique && techniqueCount > 0 && openCost > partnerPassiveOpenCosts[star].coins) {
            inferred.technique = Math.round((openCost - partnerPassiveOpenCosts[star].coins) / techniqueCount);
        }

        const normalCount = Number(detail.normal_count || 0);
        const deepCount = Number(detail.deep_count || 0);
        const classCost = Number(detail.class_cost || 0);
        if (!classCost || (!normalCount && !deepCount)) return;

        const normalRule = partnerPassiveClassCosts[star].normal;
        const deepRule = partnerPassiveClassCosts[star].deep;
        const coinCost = normalCount * normalRule.coins + deepCount * deepRule.coins;
        const materialCost = classCost - coinCost;
        if (materialCost <= 0) return;

        const inkCount = normalCount * normalRule.ink + deepCount * deepRule.ink;
        const fineInkCount = normalCount * normalRule.fineInk + deepCount * deepRule.fineInk;
        if (inkCount > 0 && fineInkCount === 0 && !inferred.ink) {
            inferred.ink = Math.round(materialCost / inkCount);
        }
        if (fineInkCount > 0 && inkCount === 0 && !inferred.fineInk) {
            inferred.fineInk = Math.round(materialCost / fineInkCount);
        }
    });
    return inferred;
}

function setPartnerPassiveMaterialInput(id, explicitValue, savedKey, inferredValue) {
    const input = document.getElementById(id);
    if (explicitValue !== undefined && explicitValue !== null && explicitValue !== '') {
        input.value = explicitValue;
    } else if (!input.value) {
        fillPartnerInputFromSavedPrice(input, savedKey);
        if (!input.value && inferredValue) {
            input.value = String(inferredValue);
        }
    }
    normalizePartnerCostInput(input);
}

function importPartnerRecordFromButton(button) {
    const item = JSON.parse(button.dataset.partnerRecord);
    const levelDetail = parsePartnerDetail(item.level_detail) || {};
    const marrowDetail = parsePartnerDetail(item.marrow_detail) || {};
    const activeDetails = parsePartnerDetail(item.active_skill_detail) || [];
    const passiveDetails = parsePartnerDetail(item.passive_skill_detail) || [];
    const firstPassiveDetailWithPrices = passiveDetails.find(detail => detail.ink_price || detail.fine_ink_price || detail.technique_price) || {};
    const inferredPassivePrices = inferPartnerPassiveMaterialPrices(passiveDetails);

    document.getElementById('partnerLevelStart').value = levelDetail.start_level || '';
    document.getElementById('partnerLevelTarget').value = levelDetail.target_level || '';
    setPartnerSelectValue(document.getElementById('partnerLevelItem'), levelDetail.item_name || '');
    document.getElementById('partnerLevelItemPrice').value = levelDetail.item_price || '';
    document.getElementById('partnerLevelItemCount').value = levelDetail.item_count || '';
    document.getElementById('partnerAddLevelCost').value = item.level_cost || levelDetail.cost || '';

    const marrowSelect = document.getElementById('partnerMarrowRange');
    const marrowOption = Array.from(marrowSelect.options).find(option => {
        const matchesRange = marrowDetail.range && option.textContent === marrowDetail.range;
        const matchesCount = marrowDetail.count !== undefined
            && marrowDetail.count !== null
            && marrowDetail.count !== ''
            && Number(option.value) === Number(marrowDetail.count);
        return matchesRange || matchesCount;
    });
    setPartnerSelectValue(marrowSelect, marrowOption?.value || '');
    document.getElementById('partnerMarrowPillPrice').value = marrowDetail.pill_price || '';
    document.getElementById('partnerMarrowCount').value = marrowDetail.count || '';
    document.getElementById('partnerAddMarrowCost').value = item.marrow_cost || marrowDetail.cost || '';
    setPartnerPassiveMaterialInput('partnerInkPrice', firstPassiveDetailWithPrices.ink_price, 'ink', inferredPassivePrices.ink);
    setPartnerPassiveMaterialInput('partnerFineInkPrice', firstPassiveDetailWithPrices.fine_ink_price, 'fineInk', inferredPassivePrices.fineInk);
    setPartnerPassiveMaterialInput('partnerTechniquePrice', firstPassiveDetailWithPrices.technique_price, 'technique', inferredPassivePrices.technique);

    document.getElementById('partnerActiveSkillRows').innerHTML = '';
    (activeDetails.length ? activeDetails : [{}]).forEach(detail => {
        addPartnerActiveSkillRow();
        const row = document.querySelector('#partnerActiveSkillRows .partner-active-skill-row:last-child');
        setPartnerSelectValue(row.querySelector('.partner-active-star'), detail.star || '');
        populatePartnerActiveSkillNames(row);
        setPartnerSelectValue(row.querySelector('.partner-active-name'), detail.name || '');
        setPartnerSelectValue(row.querySelector('.partner-active-target-level'), detail.target_level || '');
        row.querySelector('.partner-active-book-price').value = detail.book_price || '';
        row.querySelector('.partner-active-book-count').value = detail.book_count || '';
        row.querySelector('.partner-active-cost').value = detail.cost || '';
    });

    document.getElementById('partnerPassiveSkillRows').innerHTML = '';
    (passiveDetails.length ? passiveDetails : [{}]).forEach(detail => {
        addPartnerPassiveSkillRow();
        const row = document.querySelector('#partnerPassiveSkillRows .partner-passive-skill-row:last-child');
        setPartnerSelectValue(row.querySelector('.partner-passive-star'), detail.star || '');
        populatePartnerPassiveSkillNames(row);
        setPartnerSelectValue(row.querySelector('.partner-passive-name'), detail.name || '');
        setPartnerSelectValue(row.querySelector('.partner-passive-target-level'), detail.target_level || '');
        row.querySelector('.partner-passive-normal-count').value = detail.normal_count || '';
        row.querySelector('.partner-passive-deep-count').value = detail.deep_count || '';
        row.querySelector('.partner-passive-open-cost').value = detail.open_cost || '';
        row.querySelector('.partner-passive-class-cost').value = detail.class_cost || '';
        row.querySelector('.partner-passive-cost').value = detail.cost || '';
        row.dataset.preserveImportedCost = 'true';
    });

    document.getElementById('partnerAddActiveSkillCost').value = item.active_skill_cost || '';
    document.getElementById('partnerPassiveOpenCost').value = item.passive_open_cost || '';
    document.getElementById('partnerPassiveClassCost').value = item.passive_class_cost || '';
    document.getElementById('partnerAddPassiveSkillCost').value = item.passive_skill_cost || '';
    document.getElementById('partnerAddTotalCost').value = item.total_cost || '';
    document.getElementById('partnerDiscount').value = item.discount || '';
    document.getElementById('partnerDiscountedTotalCost').value = item.discounted_total_cost || '';
    document.getElementById('partnerAddNote').value = item.note || '';
    getPartnerCostInputIds().forEach(id => normalizePartnerCostInput(document.getElementById(id)));
    refreshPartnerDynamicCostInputClasses();
    updatePartnerLevelCost();
    updatePartnerMarrowCost();
    updatePartnerActiveSkillCost();
    updatePartnerPassiveSkillCost();
    updatePartnerTotalCost();
    refreshCustomSelects();
    showMessage('partnerAddMessage', '已导入记录，可继续调整后重新记录', 'success');
}

getPartnerCostInputIds().forEach(id => {
    const input = document.getElementById(id);
    input.addEventListener('input', () => {
        normalizePartnerCostInput(input);
        savePartnerStaticItemPrice(id);
        if (id === 'partnerLevelItemPrice') {
            updatePartnerLevelCost();
        }
        if (id === 'partnerMarrowPillPrice') {
            updatePartnerMarrowCost();
        }
        if (['partnerInkPrice', 'partnerFineInkPrice', 'partnerTechniquePrice'].includes(id)) {
            clearAllPartnerPassiveImportedPreserve();
            updatePartnerPassiveSkillCost();
        }
        if (getPartnerComponentCostInputIds().includes(id)) {
            updatePartnerTotalCost();
        }
    });
});

['partnerLevelStart', 'partnerLevelTarget', 'partnerLevelItem'].forEach(id => {
    document.getElementById(id).addEventListener('input', updatePartnerLevelCost);
    document.getElementById(id).addEventListener('change', updatePartnerLevelCost);
});

document.getElementById('partnerLevelItem').addEventListener('change', fillPartnerLevelItemPrice);

document.getElementById('partnerMarrowRange').addEventListener('change', updatePartnerMarrowCost);
document.getElementById('partnerDiscount').addEventListener('input', updatePartnerDiscountedTotalCost);

restorePartnerStaticItemPrices();

document.getElementById('partnerAddForm').addEventListener('submit', async event => {
    event.preventDefault();
    updatePartnerLevelCost();
    updatePartnerMarrowCost();
    updatePartnerActiveSkillCost();
    updatePartnerPassiveSkillCost();
    const data = {
        name: '子女成本',
        level_cost: readPartnerCost('partnerAddLevelCost'),
        marrow_cost: readPartnerCost('partnerAddMarrowCost'),
        active_skill_cost: readPartnerCost('partnerAddActiveSkillCost'),
        passive_open_cost: readPartnerCost('partnerPassiveOpenCost'),
        passive_class_cost: readPartnerCost('partnerPassiveClassCost'),
        passive_skill_cost: readPartnerCost('partnerAddPassiveSkillCost'),
        total_cost: readPartnerCost('partnerAddTotalCost'),
        discount: document.getElementById('partnerDiscount').value ? Number(document.getElementById('partnerDiscount').value) : null,
        discounted_total_cost: readPartnerCost('partnerDiscountedTotalCost') || null,
        level_detail: stringifyPartnerDetail(collectPartnerLevelDetail()),
        marrow_detail: stringifyPartnerDetail(collectPartnerMarrowDetail()),
        active_skill_detail: stringifyPartnerDetail(collectPartnerActiveSkillDetails()),
        passive_skill_detail: stringifyPartnerDetail(collectPartnerPassiveSkillDetails()),
        note: document.getElementById('partnerAddNote').value
    };

    if (data.total_cost > MAX_PRICE) {
        showMessage('partnerAddMessage', '总成本不能超过100亿', 'error');
        return;
    }

    try {
        const response = await fetch(`${PARTNERS_API}/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        if (response.ok) {
            showMessage('partnerAddMessage', `成功记录: ${formatPrice(result.total_cost)}`, 'success');
            document.getElementById('partnerAddForm').reset();
            document.getElementById('partnerLevelItemCount').value = '';
            document.getElementById('partnerMarrowCount').value = '';
            document.getElementById('partnerActiveSkillRows').innerHTML = '';
            document.getElementById('partnerPassiveSkillRows').innerHTML = '';
            document.getElementById('partnerPassiveOpenCost').value = '';
            document.getElementById('partnerPassiveClassCost').value = '';
            document.getElementById('partnerDiscountedTotalCost').value = '';
            addPartnerActiveSkillRow();
            addPartnerPassiveSkillRow();
            restorePartnerStaticItemPrices();
            resetPartnerCostInputClasses();
            refreshCustomSelects();
        } else {
            showMessage('partnerAddMessage', `记录失败: ${result.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('partnerAddMessage', `网络错误: ${error.message}`, 'error');
    }
});

document.getElementById('partnerSearchForm').addEventListener('submit', async event => {
    event.preventDefault();
    const params = new URLSearchParams();
    const keyword = document.getElementById('partnerSearchKeyword').value;
    if (keyword) params.append('keyword', keyword);

    const loading = document.getElementById('partnerSearchLoading');
    const resultDiv = document.getElementById('partnerSearchResult');
    loading.style.display = 'block';
    resultDiv.innerHTML = '';

    try {
        const response = await fetch(`${PARTNERS_API}/search?${params.toString()}`);
        const data = await response.json();
        loading.style.display = 'none';
        if (!response.ok) {
            resultDiv.innerHTML = `<div class="error">查询失败: ${data.detail || '未知错误'}</div>`;
            return;
        }
        if (data.length === 0) {
            resultDiv.innerHTML = '<div class="empty-state">未找到匹配的子女成本记录</div>';
            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>等级成本</th>
                        <th>洗髓成本</th>
                        <th>主动技能成本</th>
                        <th>被动开课</th>
                        <th>被动上课</th>
                        <th>总成本</th>
                        <th>折扣</th>
                        <th>折扣价</th>
                        <th>备注</th>
                        <th>记录日期</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
        `;
        data.forEach(item => {
            const purchasePrice = item.discounted_total_cost || item.total_cost;
            html += `
                <tr>
                    <td class="price-tag ${getPriceClass(item.level_cost)}">${formatPrice(item.level_cost)}</td>
                    <td class="price-tag ${getPriceClass(item.marrow_cost)}">${formatPrice(item.marrow_cost)}</td>
                    <td class="price-tag ${getPriceClass(item.active_skill_cost)}">${formatPrice(item.active_skill_cost)}</td>
                    <td class="price-tag ${getPriceClass(item.passive_open_cost || 0)}">${formatPrice(item.passive_open_cost || 0)}</td>
                    <td class="price-tag ${getPriceClass(item.passive_class_cost || 0)}">${formatPrice(item.passive_class_cost || 0)}</td>
                    <td class="price-tag ${getPriceClass(item.total_cost)}">${formatPrice(item.total_cost)}</td>
                    <td>${item.discount || '-'}</td>
                    <td class="price-tag ${getPriceClass(item.discounted_total_cost || 0)}">${item.discounted_total_cost ? formatPrice(item.discounted_total_cost) : '-'}</td>
                    <td class="attr-text">${escapeHtml(item.note || '-')}</td>
                    <td>${item.record_date}</td>
                    <td>
                        <button class="btn-secondary btn-small" data-partner-record="${escapeHtml(JSON.stringify(item))}" onclick="importPartnerRecordFromButton(this)">导入</button>
                        ${purchaseButtonHtml('partners', item.id, '子女成本', buildPartnerSummary(item), purchasePrice)}
                        <button class="btn-danger" onclick="deletePartner(${item.id}, this)">删除</button>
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

addPartnerActiveSkillRow();
addPartnerPassiveSkillRow();
enhanceAllCustomSelects();
