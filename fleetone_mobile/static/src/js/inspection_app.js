/* Phone inspection workspace. IndexedDB stores pending evidence, scoped to login/company. */
const root = document.getElementById('fo-di-app');
if (root) {
    let identity = null, current = null;
    const status = root.querySelector('[data-status]');
    const select = root.querySelector('[data-trip]');
    const company = root.querySelector('[data-company]');
    const type = root.querySelector('[data-type]');
    const body = root.querySelector('[data-lines]');
    const message = text => { status.textContent = text; };
    async function rpc(path, params = {}) {
        params = {company_id:Number(company.value)||false,...params};
        const response = await fetch(`/fleetone/mobile/inspection/${path}`, {
            method: 'POST', credentials: 'same-origin', headers: {'Content-Type':'application/json','X-FleetOne-Mobile':'pairing'},
            body: JSON.stringify({jsonrpc:'2.0',method:'call',params,id:Date.now()})
        });
        const result = await response.json();
        if (result.error) throw new Error(result.error.data?.message || result.error.message || 'Permintaan gagal');
        if (!result.result) throw new Error('Sesi login berakhir. Login kembali.');
        return result.result;
    }
    const database = new Promise((resolve, reject) => {
        const req = indexedDB.open('fleetone-inspection-evidence-v1',1);
        req.onupgradeneeded = () => req.result.createObjectStore('queue',{keyPath:'submission_key'});
        req.onsuccess = () => resolve(req.result); req.onerror = () => reject(req.error);
    });
    async function dbAction(mode, action) {
        const db = await database;
        return new Promise((resolve,reject) => {
            const tx = db.transaction('queue',mode); const request = action(tx.objectStore('queue'));
            tx.oncomplete = () => resolve(request.result); tx.onerror = () => reject(tx.error);
        });
    }
    function show(record) {
        current = record; body.replaceChildren();
        message(`${record.name} — ${record.trip}. Isi setiap item, lalu simpan ke antrean.`);
        for (const line of record.lines) {
            const card = document.createElement('fieldset'); card.className='border rounded p-3 mb-3'; card.dataset.id=line.id;
            const title = document.createElement('legend'); title.className='fs-6';
            title.textContent = `${line.name}${line.critical ? ' — KRITIS' : ''}`; card.append(title);
            const result = document.createElement('select'); result.className='form-select mb-2'; result.dataset.result='1';
            for (const [value,text] of [['unchecked','Belum diperiksa'],['pass','Lulus'],['fail','Gagal'],...(line.allow_na ? [['na','Tidak berlaku']] : [])]) {
                const option = document.createElement('option'); option.value=value; option.textContent=text; option.selected=value===line.result; result.append(option);
            }
            card.append(result);
            const comment = document.createElement('textarea'); comment.className='form-control mb-2'; comment.placeholder='Catatan kondisi / alasan gagal'; comment.value=line.comment; comment.dataset.comment='1'; card.append(comment);
            if (line.measurement) {
                const label = document.createElement('label'); label.textContent=`Nilai (${line.unit}), rentang ${line.min}–${line.max}`;
                const input=document.createElement('input'); input.type='number'; input.step='any'; input.className='form-control mb-2'; input.dataset.value='1'; input.value=line.value_entered ? line.value : ''; label.append(input); card.append(label);
            }
            const photoLabel = document.createElement('label'); photoLabel.textContent=line.photo_required ? 'Foto wajib jika gagal (maks. 5)' : 'Foto bukti (maks. 5)';
            const photos = document.createElement('input'); photos.type='file'; photos.accept='image/*'; photos.multiple=true; photos.setAttribute('capture','environment'); photos.dataset.photos='1'; photos.className='form-control'; photoLabel.append(photos); card.append(photoLabel); body.append(card);
        }
    }
    async function connect() {
        identity = await rpc('bootstrap'); select.replaceChildren();
        if (!company.options.length) {
            for (const item of identity.companies) {
                const option=document.createElement('option'); option.value=item.id; option.textContent=item.name;
                option.selected=item.id===identity.company_id; company.append(option);
            }
        }
        for (const trip of identity.trips) {
            const option=document.createElement('option'); option.value=trip.id; option.textContent=`${trip.name} — ${trip.vehicle}`; select.append(option);
        }
        message('Terhubung. Pilih Trip lalu Muat Checklist.');
    }
    company.onchange = () => { current=null; body.replaceChildren(); connect().catch(e=>message(e.message)); };
    async function resize(file) {
        if (!file.type.startsWith('image/')) throw new Error('Pilih file gambar.');
        const bitmap = await createImageBitmap(file);
        const ratio = Math.min(1,1280/Math.max(bitmap.width,bitmap.height));
        const canvas = document.createElement('canvas'); canvas.width=Math.max(1,Math.round(bitmap.width*ratio)); canvas.height=Math.max(1,Math.round(bitmap.height*ratio));
        canvas.getContext('2d').drawImage(bitmap,0,0,canvas.width,canvas.height); bitmap.close();
        return {name:file.name,image:canvas.toDataURL('image/jpeg',0.75).split(',')[1]};
    }
    root.querySelector('[data-load]').onclick = async () => {
        try { if (!select.value) throw new Error('Tidak ada Trip aktif yang dapat diakses.'); show(await rpc('load',{trip_id:Number(select.value),inspection_type:type.value})); }
        catch(e) { message(e.message); }
    };
    root.querySelector('[data-save]').onclick = async () => {
        try {
            if (!current) throw new Error('Muat checklist saat masih online terlebih dahulu.');
            if (!root.querySelector('[data-confirm]').checked) throw new Error('Konfirmasi hasil pemeriksaan.');
            const lines=[];
            for (const card of body.querySelectorAll('fieldset')) {
                const files=[...card.querySelector('[data-photos]').files];
                if(files.length>5) throw new Error('Maksimal lima foto per item.');
                const value=card.querySelector('[data-value]')?.value ?? '';
                lines.push({id:Number(card.dataset.id),result:card.querySelector('[data-result]').value,
                    comment:card.querySelector('[data-comment]').value,value:value || 0,value_entered:value !== '',photos:await Promise.all(files.map(resize))});
            }
            const key=`inspection-${current.id}-${current.user_id}-${current.company_id}`;
            const packet={inspection_id:current.id,submission_key:key,user_id:current.user_id,company_id:current.company_id,lines,confirmed:true};
            await dbAction('readwrite',s=>s.put(packet)); message('Bukti tersimpan di perangkat. Tekan Kirim Antrean saat online.');
        } catch(e) { message(e.message); }
    };
    root.querySelector('[data-sync]').onclick = async () => {
        try {
            const active=await rpc('bootstrap'); const queued=await dbAction('readonly',s=>s.getAll()); let sent=0;
            for (const item of queued) {
                if(item.user_id!==active.user_id || item.company_id!==active.company_id) continue;
                const result=await rpc('post',item);
                if(result.state==='posted') { await dbAction('readwrite',s=>s.delete(item.submission_key)); sent++; }
            }
            message(`${sent} inspeksi berhasil diposting. Antrean gagal tetap disimpan untuk diperbaiki dan dikirim ulang.`);
        } catch(e) { message(`Belum terkirim: ${e.message}. Bukti tetap berada dalam antrean perangkat.`); }
    };
    root.querySelector('[data-clear]').onclick = async () => {
        if(window.confirm('Hapus semua antrean inspeksi pada browser ini? Bukti yang belum dikirim akan hilang.')) {
            await dbAction('readwrite',s=>s.clear()); message('Antrean lokal dihapus.');
        }
    };
    connect().catch(e=>message(`Belum terhubung: ${e.message}. Antrean tersimpan tetap dapat dikirim setelah login dan online.`));
}
