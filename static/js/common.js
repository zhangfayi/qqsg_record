const API_BASE = '/equipment';
const YUANSHEN_API = '/yuanshen';
const MAX_PRICE = 10000000000;
const priceClasses = ['price-white', 'price-blue', 'price-green', 'price-orange', 'price-pink', 'price-red', 'price-yellow', 'price-sky'];
window.IS_DEMO_MODE = false;
window.DEMO_MODE_READY = Promise.resolve(false);

async function loadDemoMode() {
    try {
        const response = await fetch('/demo-status');
        if (!response.ok) {
            return;
        }
        const status = await response.json();
        window.IS_DEMO_MODE = Boolean(status.demo_mode);
        document.getElementById('demoModeBanner')?.classList.toggle('active', Boolean(status.demo_mode));
        return window.IS_DEMO_MODE;
    } catch (_error) {
        // The banner is informational only; normal page behavior should continue.
        return false;
    }
}

function showMessage(elementId, message, type) {
    const element = document.getElementById(elementId);
    if (!element) return;
    if (element.classList.contains('result-container')) {
        const messageElement = document.createElement('div');
        messageElement.className = `message ${type}`;
        messageElement.textContent = message;
        messageElement.style.display = 'block';
        element.parentNode.insertBefore(messageElement, element);
        setTimeout(() => {
            messageElement.remove();
        }, 3000);
        return;
    }
    element.textContent = message;
    element.className = `message ${type}`;
    element.style.display = 'block';
    setTimeout(() => {
        element.style.display = 'none';
    }, 3000);
}

function confirmAction(message, confirmText = '确定删除', cancelText = '取消') {
    return new Promise(resolve => {
        const existing = document.getElementById('appConfirmOverlay');
        if (existing) {
            existing.remove();
        }

        const overlay = document.createElement('div');
        overlay.id = 'appConfirmOverlay';
        overlay.className = 'app-confirm-overlay';
        overlay.innerHTML = `
            <div class="app-confirm-dialog" role="dialog" aria-modal="true" aria-labelledby="appConfirmTitle">
                <h3 id="appConfirmTitle">确认操作</h3>
                <p>${escapeBasicHtml(message)}</p>
                <div class="btn-group compact app-confirm-actions">
                    <button type="button" class="btn-secondary" data-confirm-cancel>${cancelText}</button>
                    <button type="button" class="btn-danger" data-confirm-ok>${confirmText}</button>
                </div>
            </div>
        `;

        const close = result => {
            overlay.remove();
            resolve(result);
        };

        overlay.querySelector('[data-confirm-ok]').addEventListener('click', () => close(true));
        overlay.querySelector('[data-confirm-cancel]').addEventListener('click', () => close(false));
        overlay.addEventListener('click', event => {
            if (event.target === overlay) {
                close(false);
            }
        });
        document.addEventListener('keydown', function onKeydown(event) {
            if (!document.getElementById('appConfirmOverlay')) {
                document.removeEventListener('keydown', onKeydown);
                return;
            }
            if (event.key === 'Escape') {
                document.removeEventListener('keydown', onKeydown);
                close(false);
            }
        });

        document.body.appendChild(overlay);
        overlay.querySelector('[data-confirm-cancel]').focus();
    });
}

function escapeBasicHtml(value) {
    return String(value ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
}

function hasDisplayValue(value) {
    return value !== undefined && value !== null && value !== '';
}

function displayValue(value, fallback = '-') {
    return hasDisplayValue(value) ? value : fallback;
}

function formatPrice(price) {
    if (!hasDisplayValue(price)) return '-';
    return Number(price).toLocaleString('zh-CN');
}

function getPriceClass(price) {
    price = Number(price || 0);
    if (price >= 10000000000) return 'price-sky';
    if (price >= 1000000000) return 'price-yellow';
    if (price >= 100000000) return 'price-red';
    if (price >= 10000000) return 'price-pink';
    if (price >= 1000000) return 'price-orange';
    if (price >= 100000) return 'price-green';
    if (price >= 10000) return 'price-blue';
    return 'price-white';
}

function switchPage(page) {
    document.getElementById('pageEquipment').classList.toggle('active', page === 'equipment');
    document.getElementById('pageYuanshen').classList.toggle('active', page === 'yuanshen');
    document.getElementById('pageLingpo').classList.toggle('active', page === 'lingpo');
    document.getElementById('pageAoyi').classList.toggle('active', page === 'aoyi');
    document.getElementById('pageLingshou').classList.toggle('active', page === 'lingshou');
    document.getElementById('pageLingzhu').classList.toggle('active', page === 'lingzhu');
    document.getElementById('pageOtherItems').classList.toggle('active', page === 'otherItems');
    document.getElementById('pagePartners').classList.toggle('active', page === 'partners');
    document.getElementById('pagePurchases').classList.toggle('active', page === 'purchases');
    document.getElementById('pageOptions').classList.toggle('active', page === 'options');
    document.getElementById('tabEquipment').classList.toggle('active', page === 'equipment');
    document.getElementById('tabYuanshen').classList.toggle('active', page === 'yuanshen');
    document.getElementById('tabLingpo').classList.toggle('active', page === 'lingpo');
    document.getElementById('tabAoyi').classList.toggle('active', page === 'aoyi');
    document.getElementById('tabLingshou').classList.toggle('active', page === 'lingshou');
    document.getElementById('tabLingzhu').classList.toggle('active', page === 'lingzhu');
    document.getElementById('tabOtherItems').classList.toggle('active', page === 'otherItems');
    document.getElementById('tabPartners').classList.toggle('active', page === 'partners');
    document.getElementById('tabPurchases').classList.toggle('active', page === 'purchases');
    document.getElementById('tabOptions').classList.toggle('active', page === 'options');
    if (typeof ensureOptionsForPage === 'function') {
        ensureOptionsForPage(page);
    }
    if (page === 'options' && typeof loadOptionAdmin === 'function') {
        loadOptionAdmin();
    }
}

function getSelectDisplayText(select) {
    const selectedOption = select.options[select.selectedIndex];
    return selectedOption ? selectedOption.textContent : select.value;
}

function selectUsesPlusPrefix(select) {
    return select.dataset.valuePrefix === '+' || Array.from(select.options).some(option => (
        option.value !== '' && option.textContent.trim().startsWith('+')
    ));
}

function normalizeCustomSelectValue(select, value) {
    const trimmed = String(value).trim();
    if (selectUsesPlusPrefix(select)) {
        return trimmed.replace(/^\+/, '');
    }
    return trimmed;
}

function formatCustomSelectText(select, value, text = value) {
    const normalized = normalizeCustomSelectValue(select, value);
    if (selectUsesPlusPrefix(select) && normalized !== '') {
        return `+${normalized}`;
    }
    return String(text);
}

function removeTemporarySelectOption(select) {
    Array.from(select.options).forEach(option => {
        if (option.dataset.temporaryOption === 'true') {
            option.remove();
        }
    });
}

function ensureSelectOption(select, value, text = value) {
    if (value === '') {
        return;
    }
    const normalized = normalizeCustomSelectValue(select, value);
    const existing = Array.from(select.options).find(option => option.value === normalized && option.dataset.temporaryOption !== 'true');
    if (existing) {
        existing.textContent = formatCustomSelectText(select, normalized, text);
        removeTemporarySelectOption(select);
        return;
    }
    removeTemporarySelectOption(select);
    const option = document.createElement('option');
    option.value = normalized;
    option.textContent = formatCustomSelectText(select, normalized, text);
    option.dataset.userOption = 'true';
    select.appendChild(option);
}

function addOptionToSelect(selectId, value, text = value) {
    const select = document.getElementById(selectId);
    if (!select || value === undefined || value === null || value === '') {
        return;
    }
    ensureSelectOption(select, String(value), String(text));
    refreshCustomSelect(select);
}

function setSelectCustomValue(select, value, text = value) {
    const normalized = normalizeCustomSelectValue(select, value);
    ensureSelectOption(select, normalized, String(text));
    select.value = normalized;
}

function setTemporarySelectValue(select, value) {
    const normalized = normalizeCustomSelectValue(select, value);
    if (!normalized) {
        removeTemporarySelectOption(select);
        select.value = '';
        return;
    }

    const existing = Array.from(select.options).find(option => option.value === normalized && option.dataset.temporaryOption !== 'true');
    if (existing) {
        removeTemporarySelectOption(select);
        select.value = normalized;
        return;
    }

    removeTemporarySelectOption(select);
    const option = document.createElement('option');
    option.value = normalized;
    option.textContent = formatCustomSelectText(select, normalized);
    option.dataset.temporaryOption = 'true';
    select.appendChild(option);
    select.value = normalized;
}

function refreshCustomSelect(select) {
    const wrapper = select.nextElementSibling;
    if (!wrapper || !wrapper.classList.contains('custom-select')) {
        return;
    }

    const input = wrapper.querySelector('.custom-select-input');
    const list = wrapper.querySelector('.custom-select-list');
    input.className = 'custom-select-input';
    const selectedOption = select.options[select.selectedIndex];
    if (selectedOption?.dataset.displayClass) {
        input.classList.add(selectedOption.dataset.displayClass);
    }
    if (document.activeElement !== input) {
        input.value = select.value === '' ? '' : getSelectDisplayText(select);
    }
    input.placeholder = getSelectDisplayText(select);
    list.innerHTML = '';

    Array.from(select.options).forEach(option => {
        const item = document.createElement('div');
        item.className = 'custom-select-option';
        if (option.dataset.displayClass) {
            item.classList.add(option.dataset.displayClass);
        }
        item.textContent = option.textContent;
        item.dataset.value = option.value;
        item.style.display = option.dataset.temporaryOption === 'true' ? 'none' : 'block';
        item.classList.toggle('selected', option.value === select.value);
        item.addEventListener('mousedown', event => {
            event.preventDefault();
            setSelectCustomValue(select, option.value, option.textContent);
            select.dispatchEvent(new Event('change', { bubbles: true }));
            refreshCustomSelect(select);
            input.value = getSelectDisplayText(select);
            wrapper.classList.remove('open');
        });
        list.appendChild(item);
    });
}

function refreshCustomSelects() {
    document.querySelectorAll('select.native-select-hidden').forEach(refreshCustomSelect);
}

function enhanceCustomSelect(select) {
    if (select.classList.contains('native-select-hidden')) {
        refreshCustomSelect(select);
        return;
    }

    select.classList.add('native-select-hidden');
    const wrapper = document.createElement('div');
    wrapper.className = 'custom-select';

    const row = document.createElement('div');
    row.className = 'custom-select-input-row';

    const input = document.createElement('input');
    input.type = 'text';
    input.className = 'custom-select-input';
    input.placeholder = getSelectDisplayText(select);

    const toggle = document.createElement('button');
    toggle.type = 'button';
    toggle.className = 'custom-select-toggle';
    toggle.textContent = '⌄';

    const list = document.createElement('div');
    list.className = 'custom-select-list';

    row.appendChild(input);
    row.appendChild(toggle);
    wrapper.appendChild(row);
    wrapper.appendChild(list);
    select.parentNode.insertBefore(wrapper, select.nextSibling);

    toggle.addEventListener('mousedown', event => {
        event.preventDefault();
        document.querySelectorAll('.custom-select.open').forEach(openSelect => {
            if (openSelect !== wrapper) {
                openSelect.classList.remove('open');
            }
        });
        refreshCustomSelect(select);
        wrapper.classList.toggle('open');
    });
    input.addEventListener('input', () => {
        const typedValue = normalizeCustomSelectValue(select, input.value);
        if (typedValue) {
            setTemporarySelectValue(select, typedValue);
            if (selectUsesPlusPrefix(select)) {
                input.value = formatCustomSelectText(select, typedValue);
            }
        } else {
            setTemporarySelectValue(select, '');
        }
        select.dispatchEvent(new Event('change', { bubbles: true }));
        refreshCustomSelect(select);
        const keyword = normalizeCustomSelectValue(select, input.value);
        wrapper.querySelectorAll('.custom-select-option').forEach(option => {
            const matches = !keyword || option.textContent.includes(keyword) || option.dataset.value.includes(keyword);
            option.style.display = matches ? 'block' : 'none';
        });
        wrapper.classList.add('open');
    });
    input.addEventListener('blur', () => {
        const normalized = normalizeCustomSelectValue(select, input.value);
        input.value = normalized ? formatCustomSelectText(select, normalized) : '';
    });
    input.addEventListener('focus', () => {
        if (input.value.trim()) {
            refreshCustomSelect(select);
            const keyword = input.value.trim();
            wrapper.querySelectorAll('.custom-select-option').forEach(option => {
                const matches = option.textContent.includes(keyword) || option.dataset.value.includes(keyword);
                option.style.display = matches ? 'block' : 'none';
            });
            wrapper.classList.add('open');
        }
    });
    select.addEventListener('change', () => refreshCustomSelect(select));
    refreshCustomSelect(select);
}

function enhanceAllCustomSelects() {
    document.querySelectorAll('select').forEach(select => {
        if (select.closest('.extra-option-sources')) {
            return;
        }
        enhanceCustomSelect(select);
    });
}

document.addEventListener('click', event => {
    if (!event.target.closest('.custom-select')) {
        document.querySelectorAll('.custom-select.open').forEach(wrapper => {
            wrapper.classList.remove('open');
        });
    }
});

document.addEventListener('DOMContentLoaded', () => {
    window.DEMO_MODE_READY = loadDemoMode();
});
