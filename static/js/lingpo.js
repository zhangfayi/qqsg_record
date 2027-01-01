const LINGPO_API = '/lingpo';

const lingpoCatalog = [
    { type: '利刃', name: '博学之灵-利刃', colors: ['绿', '蓝', '紫'] },
    { type: '利刃', name: '断魂之灵', colors: ['蓝', '紫'] },
    { type: '利刃', name: '奋迅之灵', colors: ['绿', '蓝', '紫'] },
    { type: '利刃', name: '魔咒之灵', colors: ['绿', '蓝', '紫'] },
    { type: '坚盾', name: '博学之灵-坚盾', colors: ['绿', '蓝', '紫'] },
    { type: '坚盾', name: '禁卫之灵', colors: ['绿', '蓝', '紫'] },
    { type: '灵啸', name: '博学之灵-灵啸', colors: ['绿', '蓝', '紫'] },
    { type: '灵啸', name: '破风之灵', colors: ['绿', '蓝', '紫'] },
    { type: '灵啸', name: '破空之灵', colors: ['蓝', '紫'] },
    { type: '灵啸', name: '野兽之灵', colors: ['绿', '蓝', '紫'] },
    { type: '守神', name: '专注之灵', colors: ['绿', '蓝', '紫'] }
];

const defaultLingpoOptions = {
    type: new Set(lingpoCatalog.map(item => item.type)),
    name: new Set(lingpoCatalog.map(item => item.name)),
    color: new Set(['绿', '蓝', '紫']),
    level: new Set(['0', '10', '20', '30', '40']),
    advanced: new Set(['1', '2', '3']),
    opened: new Set(['0', '1'])
};

function fillLingpoSelect(selectId, values) {
    const select = document.getElementById(selectId);
    values.forEach(value => {
        if (Array.from(select.options).some(option => option.value === String(value))) {
            return;
        }
        const option = document.createElement('option');
        option.value = value;
        option.textContent = value;
        select.appendChild(option);
    });
}

function setupLingpoSelects() {
    const types = [...defaultLingpoOptions.type];
    const names = [...defaultLingpoOptions.name];
    const colors = [...defaultLingpoOptions.color];
    const levels = [...defaultLingpoOptions.level];
    fillLingpoSelect('lingpoAddType', types);
    fillLingpoSelect('lingpoSearchType', types);
    fillLingpoSelect('lingpoAddName', names);
    fillLingpoSelect('lingpoSearchName', names);
    fillLingpoSelect('lingpoAddColor', colors);
    fillLingpoSelect('lingpoSearchColor', colors);
    fillLingpoSelect('lingpoAddLevel', levels);
    fillLingpoSelect('lingpoSearchLevel', levels);
}

function updateLingpoPriceInputClass() {
    const input = document.getElementById('lingpoAddPrice');
    input.classList.remove(...priceClasses);
    if (input.value) {
        input.classList.add(getPriceClass(Number(input.value)));
    }
}

function limitLingpoPriceInput() {
    const input = document.getElementById('lingpoAddPrice');
    input.value = input.value.replace(/\D/g, '').slice(0, 11);
    if (Number(input.value) > MAX_PRICE) {
        input.value = String(MAX_PRICE);
    }
    updateLingpoPriceInputClass();
}

function formatYesNo(value) {
    return Number(value) > 0 ? '是' : '否';
}

function formatLingpoAdvanced(value) {
    return `${Number(value) || 1}阶`;
}

function getLingpoColorClass(color) {
    return `lingpo-color-${color}`;
}

async function deleteLingpo(id, button) {
    if (!await confirmAction('确定要删除这条灵魄价格记录吗？')) return;
    try {
        const response = await fetch(`${LINGPO_API}/${id}`, { method: 'DELETE' });
        if (response.ok) {
            button.closest('tr').remove();
            showMessage('lingpoSearchResult', '删除成功', 'success');
        } else {
            const error = await response.json();
            showMessage('lingpoSearchResult', `删除失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('lingpoSearchResult', `网络错误: ${error.message}`, 'error');
    }
}

document.getElementById('lingpoAddPrice').addEventListener('input', limitLingpoPriceInput);

document.getElementById('lingpoAddForm').addEventListener('submit', async event => {
    event.preventDefault();
    const data = {
        type: document.getElementById('lingpoAddType').value,
        name: document.getElementById('lingpoAddName').value,
        color: document.getElementById('lingpoAddColor').value,
        level: parseInt(document.getElementById('lingpoAddLevel').value),
        advanced: parseInt(document.getElementById('lingpoAddAdvanced').value),
        opened: parseInt(document.getElementById('lingpoAddOpened').value),
        price: parseFloat(document.getElementById('lingpoAddPrice').value)
    };
    if (data.price > MAX_PRICE) {
        showMessage('lingpoAddMessage', '价格不能超过100亿', 'error');
        return;
    }

    try {
        const response = await fetch(`${LINGPO_API}/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (response.ok) {
            const result = await response.json();
            showMessage('lingpoAddMessage', `成功录入: ${result.name} - ${formatPrice(result.price)}金币`, 'success');
            if (typeof saveLingpoOptionsFromRecord === 'function') {
                saveLingpoOptionsFromRecord(data);
            }
            document.getElementById('lingpoAddForm').reset();
            updateLingpoPriceInputClass();
            refreshCustomSelects();
        } else {
            const error = await response.json();
            showMessage('lingpoAddMessage', `录入失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('lingpoAddMessage', `网络错误: ${error.message}`, 'error');
    }
});

document.getElementById('lingpoSearchForm').addEventListener('submit', async event => {
    event.preventDefault();
    const params = new URLSearchParams();
    [
        ['type', 'lingpoSearchType'],
        ['name', 'lingpoSearchName'],
        ['color', 'lingpoSearchColor'],
        ['level', 'lingpoSearchLevel'],
        ['advanced', 'lingpoSearchAdvanced'],
        ['opened', 'lingpoSearchOpened']
    ].forEach(([key, id]) => {
        const value = document.getElementById(id).value;
        if (value) params.append(key, value);
    });

    const loading = document.getElementById('lingpoSearchLoading');
    const resultDiv = document.getElementById('lingpoSearchResult');
    loading.style.display = 'block';
    resultDiv.innerHTML = '';

    try {
        const response = await fetch(`${LINGPO_API}/search?${params.toString()}`);
        const data = await response.json();
        loading.style.display = 'none';
        if (!response.ok) {
            resultDiv.innerHTML = `<div class="error">查询失败: ${data.detail || '未知错误'}</div>`;
            return;
        }
        if (data.length === 0) {
            resultDiv.innerHTML = '<div class="empty-state">未找到匹配的灵魄</div>';
            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>类型</th>
                        <th>名称</th>
                        <th>颜色</th>
                        <th>等级</th>
                        <th>进阶</th>
                        <th>开灵</th>
                        <th>附加属性</th>
                        <th>价格</th>
                        <th>记录日期</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
        `;
        data.forEach(item => {
            const purchaseSummary = [
                item.type,
                item.color,
                `${item.level}级`,
                `进阶：${formatLingpoAdvanced(item.advanced)}`,
                `开灵：${formatYesNo(item.opened)}`,
                item.opened_attr ? `开灵属性：${item.opened_attr}` : '',
                item.effect ? `效果：${item.effect}` : ''
            ].filter(Boolean).join('，');
            const extraParts = [
                item.opened_attr ? `开灵属性：${item.opened_attr}` : '',
                item.effect ? `效果：${item.effect}` : '',
                hasDisplayValue(item.experience) ? `经验：${item.experience}` : ''
            ].filter(Boolean).join('，');
            html += `
                <tr>
                    <td>${displayValue(item.type)}</td>
                    <td><strong class="${getLingpoColorClass(item.color)}">${displayValue(item.name)}</strong></td>
                    <td><span class="${getLingpoColorClass(item.color)}">${displayValue(item.color)}</span></td>
                    <td>${displayValue(item.level)}</td>
                    <td>${formatLingpoAdvanced(item.advanced)}</td>
                    <td>${formatYesNo(item.opened)}</td>
                    <td>${extraParts || '-'}</td>
                    <td class="price-tag ${getPriceClass(item.price)}">${formatPrice(item.price)}</td>
                    <td>${displayValue(item.record_date)}</td>
                    <td>
                        ${purchaseButtonHtml('lingpo', item.id, item.name, purchaseSummary, item.price)}
                        <button class="btn-danger" onclick="deleteLingpo(${item.id}, this)">删除</button>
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

setupLingpoSelects();
enhanceAllCustomSelects();
updateLingpoPriceInputClass();
