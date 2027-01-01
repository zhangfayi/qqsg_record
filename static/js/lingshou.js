const LINGSHOU_API = '/lingshou';

const lingshouGradeOrder = ['天品', '地品', '玄品', '妙品', '凡品'];
const lingshouGradeClasses = {
    天品: 'lingshou-grade-tian',
    地品: 'lingshou-grade-di',
    玄品: 'lingshou-grade-xuan',
    妙品: 'lingshou-grade-miao',
    凡品: 'lingshou-grade-fan'
};

const lingshouMutationColors = ['橙色', '蓝色', '绿色'];
const lingshouMutationClasses = {
    橙色: 'mutation-color-orange',
    蓝色: 'mutation-color-blue',
    绿色: 'mutation-color-green'
};

const lingshouCatalogByType = {
    猛兽: {
        天品: ['天狼'],
        地品: ['玄角龙', '霸王龙'],
        玄品: ['熊猫', '西羌豹', '巨鳄'],
        妙品: ['独角兽', '丛林狮', '野狼', '猛虎'],
        凡品: ['军山狐', '幼狮', '鹏蛇', '野猪', '狼狗']
    },
    精怪: {
        天品: ['凤凰'],
        地品: ['迷蝶', '灵鹿'],
        玄品: ['火蟾蜍', '雪妖'],
        妙品: ['蝶妖', '塔妖', '桃花精', '小龙女'],
        凡品: ['灵猫', '幽灵', '鬼火', '小雪人', '迷路精']
    },
    护甲: {
        天品: ['朱厌'],
        地品: ['巨型兽', '木牛怪'],
        玄品: ['铁甲兽', '乌蒙龟', '云梦螺'],
        妙品: ['河豚精', '野熊', '大猩猩', '白豚精'],
        凡品: ['黄河龟', '猪小强', '千足', '蚌精', '青甲虫']
    },
    魔卫: {
        天品: ['哮天犬'],
        地品: ['夜行兽', '碧魂'],
        玄品: ['风魔', '星辉', '冥王'],
        妙品: ['熔岩蝎', '水元素', '火元素', '中幽灵'],
        凡品: ['月影', '小幽灵', '小蜘蛛', '魔瞳', '蝙蝠']
    },
    长生: {
        天品: ['九尾狐'],
        地品: ['老树妖', '象王'],
        玄品: ['长尾兽', '玉蟾', '海蛇', '霜龙'],
        妙品: ['深水虾', '藤妖', '三头蛇', '水草精', '旱魃'],
        凡品: ['椰树精', '羚牛', '灵飞菇', '雪蜘蛛', '章鱼']
    },
    呆萌: {
        天品: ['双双'],
        地品: ['雪怪'],
        玄品: ['火鸡', '加油鸭'],
        妙品: ['兔宝宝', '香蕉猴', '长耳兔'],
        凡品: ['瞌睡虫', '毛毛虫', '小青蛙', '小松鼠', '小鹰']
    },
    神力: {
        天品: ['睚眦'],
        地品: ['执念鸦王', '离火'],
        玄品: ['白象', '千里驹', '御风雕'],
        妙品: ['年兽', '绿兽人', '仓鼠长'],
        凡品: ['飞刀蟹', '独眼虾', '火雉', '赤炎蚁', '泥鳅']
    },
    灵佑: {
        天品: ['白泽'],
        地品: ['敖烈'],
        玄品: ['刺羊羊', '白孔雀', '小火苗'],
        妙品: ['雪雉', '朱鹮', '羊驼'],
        凡品: ['糯米妖', '龙鼠', '金鱼', '桃花妖', '桂花妖']
    }
};

const lingshouMutationEffects = [
    '勇猛的', '疯狂的', '倔强的', '坚强的', '坚毅的',
    '顽固的', '健壮的', '向善的', '温和的', '可爱的',
    '蛮横的', '智慧的', '聪明的', '冲动的', '挑衅的',
    '稳重的', '谨慎的', '沉着的', '毅力的'
];

const lingshouSkillOptions = [
    '嗜血', '灵舞', '坚守', '专注', '裂骨', '兽性爆发', '生生不息',
    '萌动', '鳞甲', '灵犀磅礴', '福至心灵', '蓄力一击', '震慑',
    '迷失梦境', '真火', '拦截', '寒意入骨', '毁天灭地', '咒火',
    '灵狐魅惑', '凝神', '睚眦必报', '盾墙', '坚若磐石', '祥瑞血脉',
    '爆拳', '灵鹿之佑', '藕断丝连', '一心', '通达万物', '生机勃勃',
    '爪击', '高级爪击', '毒爪', '无情撕咬', '迷梦', '吸魂', '灵击',
    '幻境', '灵凤摆尾', '痛击', '迷音', '化雨', '训诫', '高级训诫',
    '管教', '高级管教', '灵咒', '强袭', '蛮力冲撞', '吞噬', '扶风',
    '高级扶风', '复苏', '焕然', '抚慰', '驱厄', '苏生', '万物复苏',
    '灵光', '裂魄', '枯木逢春', '惜时如金', '两极', '神光',
    '雷霆万钧', '舍身一搏', '重压', '鸦群', '逢凶化吉', '幻梦之境',
    '连爪', '天狼爪', '百鸟朝凤', '焰灵', '闪击', '高级闪击',
    '卫佑', '无畏', '高级无畏', '高级驱厄', '长啸', '高级长啸',
    '铜壁', '撕裂', '重击', '形若坚冰', '风沙掩护', '尖刺', '坚壳',
    '铁甲', '魔盾', '卫心', '庇佑', '隐枭之力', '魔袭', '神魂守一',
    '守心', '腾云', '无懈可击', '沉寂'
];

const lingshouCatalog = Object.entries(lingshouCatalogByType).flatMap(([type, grades]) => (
    lingshouGradeOrder.flatMap(grade => (
        (grades[grade] || []).map(name => ({ type, grade, name }))
    ))
));
const lingshouByName = new Map(lingshouCatalog.map(item => [item.name, item]));

const defaultLingshouOptions = {
    type: new Set(Object.keys(lingshouCatalogByType)),
    grade: new Set(lingshouGradeOrder),
    name: new Set(lingshouCatalog.map(item => item.name)),
    mutation: new Set(lingshouMutationColors.flatMap(color => (
        lingshouMutationEffects.map(effect => formatLingshouMutationValue(color, effect))
    ))),
    skill: new Set(lingshouSkillOptions),
    skill_level: new Set(['1', '2', '3', '4', '5'])
};

function formatLingshouMutationValue(color, effect) {
    return `${color}|${effect}`;
}

function parseLingshouMutationValue(value) {
    const text = String(value || '').trim();
    const [color, effect] = text.split('|');
    if (color && effect) {
        return { color, effect };
    }
    return { color: '', effect: text };
}

function createLingshouOption(value, text, displayClass = '') {
    const option = document.createElement('option');
    option.value = value;
    option.textContent = text;
    if (displayClass) {
        option.dataset.displayClass = displayClass;
    }
    return option;
}

function fillLingshouSelect(selectId, options) {
    const select = document.getElementById(selectId);
    options.forEach(option => select.appendChild(option));
}

function setupLingshouSelects() {
    const typeOptions = Object.keys(lingshouCatalogByType).map(type => createLingshouOption(type, type));
    const gradeOptions = lingshouGradeOrder.map(grade => (
        createLingshouOption(grade, grade, lingshouGradeClasses[grade])
    ));
    const nameOptions = lingshouCatalog.map(item => (
        createLingshouOption(item.name, item.name, lingshouGradeClasses[item.grade])
    ));
    const mutationOptions = lingshouMutationColors.flatMap(color => (
        lingshouMutationEffects.map(effect => (
            createLingshouOption(
                formatLingshouMutationValue(color, effect),
                `${effect}（${color}）`,
                lingshouMutationClasses[color]
            )
        ))
    ));
    const skillOptions = lingshouSkillOptions.map(skill => createLingshouOption(skill, skill));
    const skillLevelOptions = ['1', '2', '3', '4', '5'].map(level => (
        createLingshouOption(level, `${level}级`)
    ));

    fillLingshouSelect('lingshouAddType', typeOptions.map(option => option.cloneNode(true)));
    fillLingshouSelect('lingshouSearchType', typeOptions.map(option => option.cloneNode(true)));
    fillLingshouSelect('lingshouAddGrade', gradeOptions.map(option => option.cloneNode(true)));
    fillLingshouSelect('lingshouSearchGrade', gradeOptions.map(option => option.cloneNode(true)));
    fillLingshouSelect('lingshouAddName', nameOptions.map(option => option.cloneNode(true)));
    fillLingshouSelect('lingshouSearchName', nameOptions.map(option => option.cloneNode(true)));
    fillLingshouSelect('lingshouAddMutation', mutationOptions.map(option => option.cloneNode(true)));
    fillLingshouSelect('lingshouSearchMutation', mutationOptions.map(option => option.cloneNode(true)));
    for (let index = 1; index <= 4; index += 1) {
        fillLingshouSelect(`lingshouAddSkill${index}`, skillOptions.map(option => option.cloneNode(true)));
        fillLingshouSelect(`lingshouAddSkillLevel${index}`, skillLevelOptions.map(option => option.cloneNode(true)));
        fillLingshouSelect(`lingshouSearchSkill${index}`, skillOptions.map(option => option.cloneNode(true)));
        fillLingshouSelect(`lingshouSearchSkillLevel${index}`, skillLevelOptions.map(option => option.cloneNode(true)));
    }
}

function updateLingshouPriceInputClass() {
    const input = document.getElementById('lingshouAddPrice');
    input.classList.remove(...priceClasses);
    if (input.value) {
        input.classList.add(getPriceClass(Number(input.value)));
    }
}

function limitLingshouPriceInput() {
    const input = document.getElementById('lingshouAddPrice');
    input.value = input.value.replace(/\D/g, '').slice(0, 11);
    if (Number(input.value) > MAX_PRICE) {
        input.value = String(MAX_PRICE);
    }
    updateLingshouPriceInputClass();
}

function getLingshouGradeClass(grade) {
    return lingshouGradeClasses[grade] || '';
}

function getLingshouMutationClass(color) {
    return lingshouMutationClasses[color] || '';
}

function autofillLingshouByName(mode) {
    const prefix = mode === 'add' ? 'lingshouAdd' : 'lingshouSearch';
    const name = document.getElementById(`${prefix}Name`).value;
    const item = lingshouByName.get(name);
    if (!item) return;
    document.getElementById(`${prefix}Type`).value = item.type;
    document.getElementById(`${prefix}Grade`).value = item.grade;
    refreshCustomSelects();
}

function buildLingshouPayload() {
    const mutation = parseLingshouMutationValue(document.getElementById('lingshouAddMutation').value);
    const levelValue = document.getElementById('lingshouAddLevel').value.trim();
    const data = {
        type: document.getElementById('lingshouAddType').value,
        grade: document.getElementById('lingshouAddGrade').value,
        name: document.getElementById('lingshouAddName').value,
        level: levelValue ? parseInt(levelValue) : null,
        mutation_effect: mutation.effect,
        mutation_color: mutation.color,
        price: parseFloat(document.getElementById('lingshouAddPrice').value)
    };
    for (let index = 1; index <= 4; index += 1) {
        const skill = document.getElementById(`lingshouAddSkill${index}`).value;
        const level = document.getElementById(`lingshouAddSkillLevel${index}`).value;
        if (skill) {
            data[`skill_${index}`] = skill;
        }
        if (level) {
            data[`skill_level_${index}`] = parseInt(level);
        }
    }
    return data;
}

function validateLingshouSkills(data) {
    for (let index = 1; index <= 4; index += 1) {
        const skill = data[`skill_${index}`];
        const level = data[`skill_level_${index}`];
        if (skill && !level) {
            return `请选择技能${index}等级`;
        }
        if (!skill && level) {
            return `请选择技能${index}`;
        }
        if (level && (level < 1 || level > 5)) {
            return `技能${index}等级只能是1-5`;
        }
    }
    return '';
}

function getLingshouSkillList(item) {
    return Array.from({ length: 4 }, (_, index) => {
        const skillIndex = index + 1;
        const skill = item[`skill_${skillIndex}`];
        const level = item[`skill_level_${skillIndex}`];
        if (!skill) return '';
        return level ? `${skill}${level}级` : skill;
    }).filter(Boolean);
}

function appendLingshouMutationParam(params, value) {
    const mutation = parseLingshouMutationValue(value);
    if (mutation.effect) params.append('mutation_effect', mutation.effect);
    if (mutation.color) params.append('mutation_color', mutation.color);
}

async function deleteLingshou(id, button) {
    if (!await confirmAction('确定要删除这条灵兽价格记录吗？')) return;
    try {
        const response = await fetch(`${LINGSHOU_API}/${id}`, { method: 'DELETE' });
        if (response.ok) {
            button.closest('tr').remove();
            showMessage('lingshouSearchResult', '删除成功', 'success');
        } else {
            const error = await response.json();
            showMessage('lingshouSearchResult', `删除失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('lingshouSearchResult', `网络错误: ${error.message}`, 'error');
    }
}

document.getElementById('lingshouAddPrice').addEventListener('input', limitLingshouPriceInput);
document.getElementById('lingshouAddLevel').addEventListener('input', function() {
    this.value = this.value.replace(/\D/g, '').slice(0, 3);
});
document.getElementById('lingshouSearchLevel').addEventListener('input', function() {
    this.value = this.value.replace(/\D/g, '').slice(0, 3);
});
document.getElementById('lingshouAddName').addEventListener('change', () => autofillLingshouByName('add'));
document.getElementById('lingshouSearchName').addEventListener('change', () => autofillLingshouByName('search'));

document.getElementById('lingshouAddForm').addEventListener('submit', async event => {
    event.preventDefault();
    const data = buildLingshouPayload();
    const skillError = validateLingshouSkills(data);
    if (skillError) {
        showMessage('lingshouAddMessage', skillError, 'error');
        return;
    }
    if (data.price > MAX_PRICE) {
        showMessage('lingshouAddMessage', '价格不能超过100亿', 'error');
        return;
    }

    try {
        const response = await fetch(`${LINGSHOU_API}/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (response.ok) {
            const result = await response.json();
            showMessage('lingshouAddMessage', `成功录入: ${result.name} - ${formatPrice(result.price)}金币`, 'success');
            if (typeof saveLingshouOptionsFromRecord === 'function') {
                saveLingshouOptionsFromRecord(data);
            }
            document.getElementById('lingshouAddForm').reset();
            updateLingshouPriceInputClass();
            refreshCustomSelects();
        } else {
            const error = await response.json();
            showMessage('lingshouAddMessage', `录入失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('lingshouAddMessage', `网络错误: ${error.message}`, 'error');
    }
});

document.getElementById('lingshouSearchForm').addEventListener('submit', async event => {
    event.preventDefault();
    const params = new URLSearchParams();
    [
        ['type', 'lingshouSearchType'],
        ['grade', 'lingshouSearchGrade'],
        ['name', 'lingshouSearchName']
    ].forEach(([key, id]) => {
        const value = document.getElementById(id).value;
        if (value) params.append(key, value);
    });
    const searchLevel = document.getElementById('lingshouSearchLevel').value.trim();
    if (searchLevel) {
        params.append('level', searchLevel);
    }
    const mutationValue = document.getElementById('lingshouSearchMutation').value;
    if (mutationValue) {
        appendLingshouMutationParam(params, mutationValue);
    }
    for (let index = 1; index <= 4; index += 1) {
        const skill = document.getElementById(`lingshouSearchSkill${index}`).value;
        const level = document.getElementById(`lingshouSearchSkillLevel${index}`).value;
        if (skill) {
            params.append(`skill_${index}`, skill);
        }
        if (level) {
            params.append(`skill_level_${index}`, level);
        }
    }

    const loading = document.getElementById('lingshouSearchLoading');
    const resultDiv = document.getElementById('lingshouSearchResult');
    loading.style.display = 'block';
    resultDiv.innerHTML = '';

    try {
        const response = await fetch(`${LINGSHOU_API}/search?${params.toString()}`);
        const data = await response.json();
        loading.style.display = 'none';
        if (!response.ok) {
            resultDiv.innerHTML = `<div class="error">查询失败: ${data.detail || '未知错误'}</div>`;
            return;
        }
        if (data.length === 0) {
            resultDiv.innerHTML = '<div class="empty-state">未找到匹配的灵兽</div>';
            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>类型</th>
                        <th>品级</th>
                        <th>灵兽名称</th>
                        <th>等级</th>
                        <th>变异效果</th>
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
            const gradeClass = getLingshouGradeClass(item.grade);
            const mutationClass = getLingshouMutationClass(item.mutation_color);
            const skills = getLingshouSkillList(item).join('，') || '-';
            const purchaseSummary = [
                item.type,
                item.grade,
                hasDisplayValue(item.level) ? `等级${item.level}` : '',
                item.max_level ? '满级' : '',
                item.mutation_effect ? `${item.mutation_effect}（${item.mutation_color}）` : '',
                item.raw_attrs ? `属性：${item.raw_attrs}` : '',
                skills !== '-' ? `技能：${skills}` : ''
            ].filter(Boolean).join('，');
            html += `
                <tr>
                    <td>${displayValue(item.type)}</td>
                    <td><span class="${gradeClass}">${displayValue(item.grade)}</span></td>
                    <td><strong class="${gradeClass}">${displayValue(item.name)}</strong></td>
                    <td>${hasDisplayValue(item.level) ? `${item.level}${item.max_level ? '（满级）' : ''}` : '-'}</td>
                    <td>${item.mutation_effect ? `<span class="${mutationClass}">${item.mutation_effect}（${item.mutation_color}）</span>` : '-'}</td>
                    <td class="attr-text">${displayValue(item.raw_attrs)}</td>
                    <td class="attr-text">${skills}</td>
                    <td class="price-tag ${getPriceClass(item.price)}">${formatPrice(item.price)}</td>
                    <td>${displayValue(item.record_date)}</td>
                    <td>
                        ${purchaseButtonHtml('lingshou', item.id, item.name, purchaseSummary, item.price)}
                        <button class="btn-danger" onclick="deleteLingshou(${item.id}, this)">删除</button>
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

setupLingshouSelects();
enhanceAllCustomSelects();
updateLingshouPriceInputClass();
