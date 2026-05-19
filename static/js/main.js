async function apiFetch(url, options = {}) {
    const headers = options.headers || {};
    headers['X-Requested-With'] = 'XMLHttpRequest';
    const res = await fetch(url, { ...options, headers });
    if (res.status === 401) {
        const data = await res.json().catch(() => ({}));
        window.location.href = data.redirect || '/login';
        return null;
    }
    return res;
}

(function() {
    // ---------- Debug ----------
    const debugLog = (msg, type='info') => {
        const log = document.getElementById('debug-log');
        if (!log) return;
        const entry = document.createElement('div');
        entry.className = 'log-entry';
        const time = new Date().toLocaleTimeString();
        const prefix = type==='error'?'[ERROR] ':(type==='warn'?'[WARN] ':'[OK] ');
        entry.style.color = type==='error'?'#f87171':(type==='warn'?'#fbbf24':'#a5b4fc');
        entry.textContent = prefix + msg + ' (' + time + ')';
        log.prepend(entry);
        if (log.children.length > 30) log.lastChild.remove();
        console.log(prefix + msg);
    };
    document.getElementById('debug-toggle')?.addEventListener('click', function() {
        const logDiv = document.querySelector('.debug-log');
        logDiv.style.display = logDiv.style.display === 'none' ? 'block' : 'none';
        this.textContent = logDiv.style.display === 'none' ? '+' : '–';
    });

    // ---------- Branding ----------
    document.getElementById('branding-form')?.addEventListener('submit', async e => {
        e.preventDefault();
        const formData = new FormData(e.target);
        if (!formData.get('logo').name) formData.delete('logo');
        if (!formData.get('bg_image').name) formData.delete('bg_image');
        const res = await apiFetch('/admin/branding', { method: 'POST', body: formData });
        if (!res) return;
        if (!res.ok) { alert('Ошибка сохранения'); return; }
        debugLog('Оформление сохранено');
        location.reload();
    });

    // ---------- Scale ----------
    const scaleSlider = document.getElementById('global-scale');
    const scaleValue = document.getElementById('scale-value');
    if (scaleSlider) {
        scaleSlider.addEventListener('input', e => {
            scaleValue.textContent = e.target.value + 'px';
            document.documentElement.style.setProperty('--global-button-size', e.target.value + 'px');
        });
        scaleSlider.addEventListener('change', async e => {
            const res = await apiFetch('/admin/scale', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({scale: parseInt(e.target.value)})
            });
            if (res) debugLog('Масштаб сохранён');
        });
    }

    // ---------- Appearance ----------
    document.getElementById('save-appearance')?.addEventListener('click', async () => {
        const payload = {
            columns: parseInt(document.getElementById('appearance-columns').value),
            gap: parseInt(document.getElementById('appearance-gap').value),
            borderRadius: parseInt(document.getElementById('appearance-radius').value),
            dragEnabled: document.getElementById('appearance-drag').checked,
            fontFamily: document.getElementById('appearance-font').value,
            buttonLogoScale: parseInt(document.getElementById('appearance-btn-logo-scale').value),
            brandLogoScale: parseInt(document.getElementById('appearance-brand-logo-scale').value),
            brandLogoPosition: document.getElementById('appearance-brand-logo-position').value,
            gapAuto: document.getElementById('appearance-gap-auto').checked
        };
        const res = await apiFetch('/admin/appearance', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(payload)
        });
        if (!res) return;
        if (res.ok) {
            debugLog('Внешний вид сохранён');
            location.reload();
        } else {
            alert('Ошибка сохранения внешнего вида');
        }
    });

    // ---------- Add button form ----------
    const addButtonForm = document.getElementById('add-button-form');
    if (addButtonForm) {
        addButtonForm.addEventListener('submit', async e => {
            e.preventDefault();
            const formData = new FormData(addButtonForm);
            const res = await apiFetch('/admin/buttons', { method: 'POST', body: formData });
            if (!res) return;
            if (!res.ok) {
                const err = await res.json().catch(() => ({ error: 'Ошибка' }));
                alert(err.error || 'Ошибка');
                return;
            }
            debugLog('Кнопка добавлена');
            location.reload();
        });
    }

    // ---------- Tabs management ----------
    document.querySelectorAll('.edit-tab-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const tabItem = this.closest('.tab-admin-item');
            tabItem.querySelector('.tab-display').style.display = 'none';
            tabItem.querySelector('.tab-edit-form').style.display = 'flex';
        });
    });
    document.querySelectorAll('.tab-cancel-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const tabItem = this.closest('.tab-admin-item');
            tabItem.querySelector('.tab-display').style.display = 'flex';
            tabItem.querySelector('.tab-edit-form').style.display = 'none';
        });
    });
    document.querySelectorAll('.tab-save-btn').forEach(btn => {
        btn.addEventListener('click', async function() {
            const tabItem = this.closest('.tab-admin-item');
            const tabId = tabItem.dataset.tabId;
            const nameInput = tabItem.querySelector('.tab-edit-name');
            const imageInput = tabItem.querySelector('.tab-edit-image');
            const formData = new FormData();
            formData.append('name', nameInput.value.trim());
            if (imageInput.files[0]) formData.append('image', imageInput.files[0]);
            const res = await apiFetch(`/admin/tabs/${tabId}`, { method: 'PUT', body: formData });
            if (!res) return;
            if (res.ok) location.reload();
            else alert('Ошибка обновления вкладки');
        });
    });
    document.querySelectorAll('.delete-tab-btn').forEach(btn => {
        btn.addEventListener('click', async function() {
            if (!confirm(window.t?.confirm_delete || 'Удалить вкладку?')) return;
            const res = await apiFetch(`/admin/tabs/${this.dataset.tabId}`, { method: 'DELETE' });
            if (!res) return;
            location.reload();
        });
    });

    // ---------- Buttons inline edit ----------
    document.querySelectorAll('.edit-btn-global').forEach(btn => {
        btn.addEventListener('click', function() {
            const btnItem = this.closest('.btn-item');
            btnItem.querySelector('.btn-display').style.display = 'none';
            btnItem.querySelector('.btn-edit-form').style.display = 'flex';
        });
    });
    document.querySelectorAll('.btn-cancel-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const btnItem = this.closest('.btn-item');
            btnItem.querySelector('.btn-display').style.display = 'flex';
            btnItem.querySelector('.btn-edit-form').style.display = 'none';
        });
    });
    document.querySelectorAll('.btn-save-btn').forEach(btn => {
        btn.addEventListener('click', async function() {
            const btnItem = this.closest('.btn-item');
            const btnId = btnItem.dataset.btnId;
            const nameInput = btnItem.querySelector('.btn-edit-name');
            const urlInput = btnItem.querySelector('.btn-edit-url');
            const logoInput = btnItem.querySelector('.btn-edit-logo');
            const formData = new FormData();
            formData.append('name', nameInput.value.trim());
            formData.append('url', urlInput.value.trim());
            if (logoInput.files[0]) formData.append('logo', logoInput.files[0]);
            const res = await apiFetch(`/admin/buttons/${btnId}`, { method: 'PUT', body: formData });
            if (!res) return;
            if (res.ok) location.reload();
            else alert('Ошибка обновления кнопки');
        });
    });

    // Delete button
    document.querySelectorAll('.delete-btn-global').forEach(btn => {
        btn.addEventListener('click', async function() {
            if (!confirm(window.t?.confirm_delete || 'Удалить кнопку?')) return;
            const res = await apiFetch(`/admin/buttons/${this.dataset.btnId}`, { method: 'DELETE' });
            if (!res) return;
            location.reload();
        });
    });

    // Move button
    document.querySelectorAll('.move-btn-select').forEach(select => {
        select.addEventListener('change', async function() {
            const targetTabId = this.value;
            if (!targetTabId) return;
            const res = await apiFetch(`/admin/buttons/${this.dataset.btnId}/move`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({tab_id: parseInt(targetTabId)})
            });
            if (!res) return;
            location.reload();
        });
    });

    // btn-logo-scale display
    const btnLogoScale = document.getElementById('appearance-btn-logo-scale');
    const btnLogoVal = document.getElementById('btn-logo-scale-value');
    if (btnLogoScale) {
        btnLogoScale.addEventListener('input', () => btnLogoVal.textContent = btnLogoScale.value + '%');
    }

    debugLog('Admin JS ready');
})();