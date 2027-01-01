const PURCHASES_API = '/purchases';

const purchaseModuleLabels = {
    equipment: '装备',
    yuanshen: '元神',
    lingpo: '灵魄',
    aoyi: '奥义',
    lingshou: '灵兽',
    lingzhu: '灵珠',
    other_items: '物品',
    partners: '子女'
};

function escapeHtml(value) {
    return String(value ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
}

function getTodayDateString() {
    const today = new Date();
    const month = String(today.getMonth() + 1).padStart(2, '0');
    const day = String(today.getDate()).padStart(2, '0');
    return `${today.getFullYear()}-${month}-${day}`;
}

function purchaseButtonHtml(sourceModule, sourceRecordId, itemName, itemSummary, price) {
    const snapshot = {
        source_module: sourceModule,
        source_record_id: sourceRecordId,
        item_name: itemName,
        item_summary: itemSummary,
        price
    };
    return `<button class="btn-secondary btn-small" data-purchase="${escapeHtml(JSON.stringify(snapshot))}" onclick="recordPurchaseFromButton(this)">已购买</button>`;
}

async function recordPurchaseFromButton(button) {
    const snapshot = JSON.parse(button.dataset.purchase);
    const quantityText = prompt('购买数量', '1');
    if (quantityText === null) return;
    const quantity = parseInt(quantityText, 10);
    if (!Number.isInteger(quantity) || quantity < 1) {
        alert('数量至少为1');
        return;
    }

    const purchaseDate = prompt('购买日期', getTodayDateString());
    if (purchaseDate === null) return;
    const seller = prompt('卖家（可空）', '');
    if (seller === null) return;
    const note = prompt('备注（可空）', '');
    if (note === null) return;

    const payload = {
        ...snapshot,
        quantity,
        purchase_date: purchaseDate || getTodayDateString(),
        seller,
        note
    };

    try {
        const response = await fetch(`${PURCHASES_API}/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const result = await response.json();
        if (response.ok) {
            alert(`已记录购买: ${result.item_name}`);
        } else {
            alert(`记录失败: ${result.detail || '未知错误'}`);
        }
    } catch (error) {
        alert(`网络错误: ${error.message}`);
    }
}

async function deletePurchase(id, button) {
    if (!await confirmAction('确定要删除这条购买记录吗？')) return;
    try {
        const response = await fetch(`${PURCHASES_API}/${id}`, { method: 'DELETE' });
        if (response.ok) {
            button.closest('tr').remove();
            showMessage('purchaseSearchMessage', '删除成功', 'success');
        } else {
            const error = await response.json();
            showMessage('purchaseSearchMessage', `删除失败: ${error.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('purchaseSearchMessage', `网络错误: ${error.message}`, 'error');
    }
}

async function deletePurchasesBySelectedDate() {
    const purchaseDate = document.getElementById('purchaseSearchDate').value;
    if (!purchaseDate) {
        showMessage('purchaseSearchMessage', '请先选择要删除的购买日期', 'error');
        return;
    }
    if (!await confirmAction(`确定要删除 ${purchaseDate} 这一天的全部购买记录吗？这个操作不能撤销。`)) {
        return;
    }
    try {
        const response = await fetch(`${PURCHASES_API}/by-date/${encodeURIComponent(purchaseDate)}`, {
            method: 'DELETE'
        });
        const result = await response.json();
        if (response.ok) {
            showMessage('purchaseSearchMessage', `已删除 ${purchaseDate} 的 ${result.deleted_count} 条购买记录`, 'success');
            document.getElementById('purchaseSearchForm').requestSubmit();
        } else {
            showMessage('purchaseSearchMessage', `删除失败: ${result.detail || '未知错误'}`, 'error');
        }
    } catch (error) {
        showMessage('purchaseSearchMessage', `网络错误: ${error.message}`, 'error');
    }
}

document.getElementById('deletePurchasesByDateButton').addEventListener('click', deletePurchasesBySelectedDate);

document.getElementById('purchaseSearchForm').addEventListener('submit', async event => {
    event.preventDefault();
    const params = new URLSearchParams();
    [
        ['source_module', 'purchaseSearchModule'],
        ['item_name', 'purchaseSearchName'],
        ['keyword', 'purchaseSearchKeyword'],
        ['purchase_date', 'purchaseSearchDate']
    ].forEach(([key, id]) => {
        const value = document.getElementById(id).value;
        if (value) params.append(key, value);
    });

    const loading = document.getElementById('purchaseSearchLoading');
    const resultDiv = document.getElementById('purchaseSearchResult');
    loading.style.display = 'block';
    resultDiv.innerHTML = '';

    try {
        const response = await fetch(`${PURCHASES_API}/search?${params.toString()}`);
        const data = await response.json();
        loading.style.display = 'none';
        if (!response.ok) {
            resultDiv.innerHTML = `<div class="error">查询失败: ${data.detail || '未知错误'}</div>`;
            return;
        }
        if (data.length === 0) {
            resultDiv.innerHTML = '<div class="empty-state">未找到匹配的购买记录</div>';
            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>来源</th>
                        <th>名称</th>
                        <th>摘要</th>
                        <th>数量</th>
                        <th>购买价</th>
                        <th>购买日期</th>
                        <th>卖家</th>
                        <th>备注</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
        `;
        data.forEach(item => {
            html += `
                <tr>
                    <td>${purchaseModuleLabels[item.source_module] || item.source_module}</td>
                    <td><strong>${escapeHtml(item.item_name)}</strong></td>
                    <td class="attr-text">${escapeHtml(item.item_summary)}</td>
                    <td>${item.quantity}</td>
                    <td class="price-tag ${getPriceClass(item.price)}">${formatPrice(item.price)}</td>
                    <td>${item.purchase_date}</td>
                    <td>${escapeHtml(item.seller || '-')}</td>
                    <td class="attr-text">${escapeHtml(item.note || '-')}</td>
                    <td><button class="btn-danger" onclick="deletePurchase(${item.id}, this)">删除</button></td>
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
