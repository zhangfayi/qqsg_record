const LINGZHU_API = '/lingzhu';

const lingzhuNames = [
    '灵珠·化血', '灵珠·寒霜', '灵珠·天罡', '灵珠·太清',
    '灵珠·炽焰', '灵珠·紫霄', '灵珠·雷鸣', '灵珠·龙涎'
];
const lingzhuColors = ['白', '绿', '蓝', '紫'];
const lingzhuTypes = ['增益配饰', '助战配饰'];
const defaultLingzhuOptions = {
    name: new Set(lingzhuNames),
    color: new Set(lingzhuColors),
    type: new Set(lingzhuTypes)
};

function escapeLingzhuHtml(value) {
    return String(value ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
}

function getLingzhuColorClass(color) {
    return {
        白: 'lingzhu-color-white',
        绿: 'lingzhu-color-green',
        蓝: 'lingzhu-color-blue',
        紫: 'lingzhu-color-purple'
    }[color] || '';
}

function fillLingzhuSelect(selectId, values) {
    const select = document.getElementById(selectId);
    if (!select) return;
    values.forEach(value => {
        const option = document.createElement('option');
        option.value = value;
        option.textContent = value;
        const colorClass = getLingzhuColorClass(value);
        if (colorClass) {
            option.dataset.displayClass = colorClass;
        }
        select.appendChild(option);
    });
}

function initLingzhuSelects() {
    fillLingzhuSelect('lingzhuAddName', lingzhuNames);
    fillLingzhuSelect('lingzhuSearchName', lingzhuNames);
    fillLingzhuSelect('lingzhuAddColor', lingzhuColors);
    fillLingzhuSelect('lingzhuSearchColor', lingzhuColors);
    fillLingzhuSelect('lingzhuAddType', lingzhuTypes);
    fillLingzhuSelect('lingzhuSearchType', lingzhuTypes);
}

function updateLingzhuPriceInputClass() {
    const input = document.getElementById('lingzhuAddPrice');
    input.classList.remove(...priceClasses);
    if (input.value) {
        input.classList.add(getPriceClass(Number(input.value)));
    }
}

function limitLingzhuPriceInput() {
    const input = document.getElementById('lingzhuAddPrice');
    input.value = input.value.replace(/\D/g, '').slice(0, 11);
    if (Number(input.value) > MAX_PRICE) {
        input.value = String(MAX_PRICE);
    }
    updateLingzhuPriceInputClass();
}

async function deleteLingzhu(id, button) {
    if (!await confirmAction('确定要删除这条灵珠价格记录吗？')) return;
    try {
        const response = await fetch(`${LINGZHU_API}/${id}`, { method: 'DELETE' });
        if (response.ok) {
            button.closest('tr').remove();
            showMessage('lingzhuSearchResult', '删除成功', 'success');
        } else {
            const error = await response.json();
            showMessage('lingzhuSearchResult', `删除失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('lingzhuSearchResult', `网络错误: ${error.message}`, 'error');
    }
}

document.getElementById('lingzhuAddPrice').addEventListener('input', limitLingzhuPriceInput);

document.getElementById('lingzhuAddForm').addEventListener('submit', async event => {
    event.preventDefault();
    const data = {
        name: document.getElementById('lingzhuAddName').value,
        color: document.getElementById('lingzhuAddColor').value || null,
        type: document.getElementById('lingzhuAddType').value || null,
        description: document.getElementById('lingzhuAddDescription').value,
        price: parseFloat(document.getElementById('lingzhuAddPrice').value)
    };
    if (data.price > MAX_PRICE) {
        showMessage('lingzhuAddMessage', '价格不能超过100亿', 'error');
        return;
    }

    try {
        const response = await fetch(`${LINGZHU_API}/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (response.ok) {
            const result = await response.json();
            showMessage('lingzhuAddMessage', `成功录入: ${result.name} - ${formatPrice(result.price)}金币`, 'success');
            if (typeof saveLingzhuOptionsFromRecord === 'function') {
                saveLingzhuOptionsFromRecord(data);
            }
            document.getElementById('lingzhuAddForm').reset();
            updateLingzhuPriceInputClass();
            refreshCustomSelects();
        } else {
            const error = await response.json();
            showMessage('lingzhuAddMessage', `录入失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('lingzhuAddMessage', `网络错误: ${error.message}`, 'error');
    }
});

document.getElementById('lingzhuSearchForm').addEventListener('submit', async event => {
    event.preventDefault();
    const params = new URLSearchParams();
    const name = document.getElementById('lingzhuSearchName').value;
    const color = document.getElementById('lingzhuSearchColor').value;
    const type = document.getElementById('lingzhuSearchType').value;
    const description = document.getElementById('lingzhuSearchDescription').value;
    if (name) params.append('name', name);
    if (color) params.append('color', color);
    if (type) params.append('type', type);
    if (description) params.append('description', description);

    const loading = document.getElementById('lingzhuSearchLoading');
    const resultDiv = document.getElementById('lingzhuSearchResult');
    loading.style.display = 'block';
    resultDiv.innerHTML = '';

    try {
        const response = await fetch(`${LINGZHU_API}/search?${params.toString()}`);
        const data = await response.json();
        loading.style.display = 'none';
        if (!response.ok) {
            resultDiv.innerHTML = `<div class="error">查询失败: ${escapeLingzhuHtml(data.detail || '未知错误')}</div>`;
            return;
        }
        if (data.length === 0) {
            resultDiv.innerHTML = '<div class="empty-state">未找到匹配的灵珠</div>';
            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>名称</th>
                        <th>颜色</th>
                        <th>类型</th>
                        <th>描述</th>
                        <th>价格</th>
                        <th>记录日期</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
        `;
        data.forEach(item => {
            const summary = [
                item.color ? `颜色：${item.color}` : '',
                item.type ? `类型：${item.type}` : '',
                item.description ? `属性：${item.description}` : ''
            ].filter(Boolean).join('；');
            const colorClass = getLingzhuColorClass(item.color);
            html += `
                <tr>
                    <td><strong class="${colorClass}">${escapeLingzhuHtml(displayValue(item.name))}</strong></td>
                    <td><span class="${colorClass}">${escapeLingzhuHtml(displayValue(item.color))}</span></td>
                    <td>${escapeLingzhuHtml(displayValue(item.type))}</td>
                    <td class="attr-text">${escapeLingzhuHtml(displayValue(item.description))}</td>
                    <td class="price-tag ${getPriceClass(item.price)}">${formatPrice(item.price)}</td>
                    <td>${displayValue(item.record_date)}</td>
                    <td>
                        ${purchaseButtonHtml('lingzhu', item.id, item.name, summary, item.price)}
                        <button class="btn-danger" onclick="deleteLingzhu(${item.id}, this)">删除</button>
                    </td>
                </tr>
            `;
        });
        html += '</tbody></table>';
        resultDiv.innerHTML = html;
    } catch (error) {
        loading.style.display = 'none';
        resultDiv.innerHTML = `<div class="error">网络错误: ${escapeLingzhuHtml(error.message)}</div>`;
    }
});

initLingzhuSelects();
enhanceAllCustomSelects();
updateLingzhuPriceInputClass();
