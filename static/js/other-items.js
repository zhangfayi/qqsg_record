const OTHER_ITEMS_API = '/other-items';

const defaultOtherItemOptions = {
    name: new Set()
};

function updateOtherItemPriceInputClass() {
    const input = document.getElementById('otherItemAddPrice');
    input.classList.remove(...priceClasses);
    if (input.value) {
        input.classList.add(getPriceClass(Number(input.value)));
    }
}

function limitOtherItemPriceInput() {
    const input = document.getElementById('otherItemAddPrice');
    input.value = input.value.replace(/\D/g, '').slice(0, 11);
    if (Number(input.value) > MAX_PRICE) {
        input.value = String(MAX_PRICE);
    }
    updateOtherItemPriceInputClass();
}

async function deleteOtherItem(id, button) {
    if (!await confirmAction('确定要删除这条物品价格记录吗？')) return;
    try {
        const response = await fetch(`${OTHER_ITEMS_API}/${id}`, { method: 'DELETE' });
        if (response.ok) {
            button.closest('tr').remove();
            showMessage('otherItemSearchResult', '删除成功', 'success');
        } else {
            const error = await response.json();
            showMessage('otherItemSearchResult', `删除失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('otherItemSearchResult', `网络错误: ${error.message}`, 'error');
    }
}

document.getElementById('otherItemAddPrice').addEventListener('input', limitOtherItemPriceInput);

document.getElementById('otherItemAddForm').addEventListener('submit', async event => {
    event.preventDefault();
    const data = {
        name: document.getElementById('otherItemAddName').value,
        description: document.getElementById('otherItemAddDescription').value,
        price: parseFloat(document.getElementById('otherItemAddPrice').value)
    };
    if (data.price > MAX_PRICE) {
        showMessage('otherItemAddMessage', '价格不能超过100亿', 'error');
        return;
    }

    try {
        const response = await fetch(`${OTHER_ITEMS_API}/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (response.ok) {
            const result = await response.json();
            showMessage('otherItemAddMessage', `成功录入: ${result.name} - ${formatPrice(result.price)}金币`, 'success');
            if (typeof saveOtherItemOptionsFromRecord === 'function') {
                saveOtherItemOptionsFromRecord(data);
            }
            document.getElementById('otherItemAddForm').reset();
            updateOtherItemPriceInputClass();
            refreshCustomSelects();
        } else {
            const error = await response.json();
            showMessage('otherItemAddMessage', `录入失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('otherItemAddMessage', `网络错误: ${error.message}`, 'error');
    }
});

document.getElementById('otherItemSearchForm').addEventListener('submit', async event => {
    event.preventDefault();
    const params = new URLSearchParams();
    const name = document.getElementById('otherItemSearchName').value;
    const description = document.getElementById('otherItemSearchDescription').value;
    if (name) params.append('name', name);
    if (description) params.append('description', description);

    const loading = document.getElementById('otherItemSearchLoading');
    const resultDiv = document.getElementById('otherItemSearchResult');
    loading.style.display = 'block';
    resultDiv.innerHTML = '';

    try {
        const response = await fetch(`${OTHER_ITEMS_API}/search?${params.toString()}`);
        const data = await response.json();
        loading.style.display = 'none';
        if (!response.ok) {
            resultDiv.innerHTML = `<div class="error">查询失败: ${data.detail || '未知错误'}</div>`;
            return;
        }
        if (data.length === 0) {
            resultDiv.innerHTML = '<div class="empty-state">未找到匹配的物品</div>';
            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>名称</th>
                        <th>描述</th>
                        <th>价格</th>
                        <th>记录日期</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
        `;
        data.forEach(item => {
            html += `
                <tr>
                    <td><strong>${displayValue(item.name)}</strong></td>
                    <td class="attr-text">${displayValue(item.description)}</td>
                    <td class="price-tag ${getPriceClass(item.price)}">${formatPrice(item.price)}</td>
                    <td>${displayValue(item.record_date)}</td>
                    <td>
                        ${purchaseButtonHtml('other_items', item.id, item.name, item.description, item.price)}
                        <button class="btn-danger" onclick="deleteOtherItem(${item.id}, this)">删除</button>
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

enhanceAllCustomSelects();
updateOtherItemPriceInputClass();
