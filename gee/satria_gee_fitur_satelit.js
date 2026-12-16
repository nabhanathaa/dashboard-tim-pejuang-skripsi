/******************************************************************************
 * SATRIA — Satelit untuk Analitik Terpadu Risiko & Intervensi Antikemiskinan
 * Tim Pejuang Skripsi · Politeknik Statistika STIS
 * AI & Coding Dashboard Challenge — Festival & Expo Sains Data Nasional 2026
 *
 * SKRIP GOOGLE EARTH ENGINE (Code Editor, JavaScript)
 * Tujuan  : mengekstrak fitur penginderaan jauh untuk 514 kabupaten/kota
 * Output  : 3 tabel CSV ke Google Drive folder 'SATRIA_GEE'
 *   (1) satria_statis_514.csv   — 514 baris, fitur yang (relatif) tetap
 *   (2) satria_panel_2019_2026.csv — 514 x 8 = 4.112 baris, fitur tahunan
 *   (3) satria_viirs_bulanan.csv   — 514 x 8 tahun, cahaya malam bulanan → tahunan
 *
 * CARA PAKAI
 *   1. Buka https://code.earthengine.google.com (akun yang punya asset UAS Visdat)
 *   2. New → File → tempel seluruh skrip ini → Run
 *   3. Cek Console: "Jumlah kab/kota = 514"
 *   4. Tab Tasks (kanan atas) → klik RUN pada ketiga tugas → RUN lagi di dialog
 *   5. Tunggu status biru → centang (±10–40 menit). File muncul di Drive/SATRIA_GEE
 *
 * Semua dataset di bawah adalah data terbuka di katalog resmi GEE.
 ******************************************************************************/

// ============================ PARAMETER =====================================
var ASSET_ID = 'projects/teknbigdata/assets/kabkota_514_gee';  // asset UAS Visdat
var FOLDER   = 'SATRIA_GEE';
var TAHUN    = [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026];
var AMBANG_LIT = 0.5;   // nW/cm²/sr: piksel dianggap "menyala"
var AMBANG_BG  = 0.3;   // nW/cm²/sr: di bawah ini dianggap derau latar (= 0)

var kab = ee.FeatureCollection(ASSET_ID).select(['kode_bps']);
print('Jumlah kab/kota (harus 514):', kab.size());

// Bobot penduduk 1 km (GPWv4.11, 2020) untuk rata-rata tertimbang penduduk
var pop = ee.ImageCollection('CIESIN/GPWv411/GPW_Population_Count')
  .filter(ee.Filter.date('2020-01-01', '2020-12-31')).first()
  .select('population_count').unmask(0).rename('pop');

// =========================== (1) FITUR STATIS ===============================
// Topografi
var dem   = ee.Image('USGS/SRTMGL1_003');
var elev  = dem.rename('elev');
var slope = ee.Terrain.slope(dem).rename('slope');

// Aksesibilitas (Oxford Malaria Atlas Project) — menit perjalanan
// (catatan: aset Oxford/MAP/accessibility_to_healthcare_2019 sedang rusak di katalog GEE → tidak dipakai)
var accCity   = ee.Image('Oxford/MAP/accessibility_to_cities_2015_v1_0')
                  .select('accessibility').rename('acc_kota');

// Kawasan terbangun GHSL (m² terbangun per piksel 100 m) epoch 2020 & 2025
var ghsl = ee.ImageCollection('JRC/GHSL/P2023A/GHS_BUILT_S');
var b20 = ee.Image(ghsl.filter(ee.Filter.eq('system:index', '2020')).first())
            .select('built_surface').divide(ee.Image.pixelArea()).rename('built_2020');
var b25 = ee.Image(ghsl.filter(ee.Filter.eq('system:index', '2025')).first())
            .select('built_surface').divide(ee.Image.pixelArea()).rename('built_2025');

// Tutupan lahan ESA WorldCover 2021 (10 m) → proporsi kelas
var wc = ee.ImageCollection('ESA/WorldCover/v200').first().select('Map');
var lc = ee.Image.cat([
  wc.eq(10).rename('lc_pohon'),
  wc.eq(30).rename('lc_rumput'),
  wc.eq(40).rename('lc_pertanian'),
  wc.eq(50).rename('lc_terbangun'),
  wc.eq(90).or(wc.eq(95)).rename('lc_lahanbasah')
]);

// Hutan & deforestasi (Hansen GFC v1.11, 2000–2023)
var gfc = ee.Image('UMD/hansen/global_forest_change_2023_v1_11');
var hutan2000 = gfc.select('treecover2000').gte(30).rename('hutan_2000');
var lossyear  = gfc.select('lossyear');
var lossAll   = lossyear.gt(0).and(hutan2000).rename('loss_2001_2023');
var lossBaru  = lossyear.gte(19).and(hutan2000).rename('loss_2019_2023');

// Kepadatan & total penduduk
var popRaw = pop.rename('pop_2020');

// --- reduksi: rata-rata biasa (skala 1 km) ---
var statMean = ee.Image.cat([elev, slope, b20, b25, hutan2000, lossAll, lossBaru])
  .reduceRegions({collection: kab, reducer: ee.Reducer.mean(), scale: 1000, tileScale: 8});

// --- tutupan lahan pada skala 100 m (proporsi kelas) ---
var statLC = lc.reduceRegions({collection: kab, reducer: ee.Reducer.mean(), scale: 100, tileScale: 16});

// --- rata-rata TERTIMBANG penduduk untuk aksesibilitas ---
var accStack = ee.Image.cat([
  accCity.multiply(pop).rename('w_acc_kota'),
  accCity.rename('acc_kota_mean'),
  popRaw
]);
var statAcc = accStack.reduceRegions({
  collection: kab,
  reducer: ee.Reducer.sum().combine({reducer2: ee.Reducer.mean(), sharedInputs: true}),
  scale: 1000, tileScale: 8
});

function joinKode(a, b) {
  var j = ee.Join.inner().apply(a, b, ee.Filter.equals({leftField: 'kode_bps', rightField: 'kode_bps'}));
  return j.map(function (p) {
    var x = ee.Feature(p.get('primary')), y = ee.Feature(p.get('secondary'));
    return ee.Feature(null, x.toDictionary().combine(y.toDictionary()));
  });
}

var statis = joinKode(joinKode(statMean, statLC), statAcc).map(function (f) {
  var p = ee.Number(f.get('pop_2020_sum')).max(1);
  return f.set({
    acc_kota_pw:         ee.Number(f.get('w_acc_kota_sum')).divide(p),
    pop_gpw_2020:        f.get('pop_2020_sum')
  });
});
print('Contoh fitur statis:', statis.limit(3));

Export.table.toDrive({
  collection: statis, description: 'satria_statis_514', folder: FOLDER, fileFormat: 'CSV',
  selectors: ['kode_bps', 'elev', 'slope', 'built_2020', 'built_2025', 'hutan_2000',
              'loss_2001_2023', 'loss_2019_2023', 'lc_pohon', 'lc_rumput', 'lc_pertanian',
              'lc_terbangun', 'lc_lahanbasah', 'acc_kota_pw', 'acc_kota_mean_mean', 'pop_gpw_2020']
});

// ======================= (2) FITUR TAHUNAN (PANEL) ==========================
var ndviIC = ee.ImageCollection('MODIS/061/MOD13A2').select('NDVI');
var lstIC  = ee.ImageCollection('MODIS/061/MOD11A2').select('LST_Day_1km');
var rainIC = ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY').select('precipitation');
var no2IC  = ee.ImageCollection('COPERNICUS/S5P/OFFL/L3_NO2')
               .select('tropospheric_NO2_column_number_density');

function panelTahun(t) {
  var d0 = ee.Date.fromYMD(t, 1, 1), d1 = d0.advance(1, 'year');
  var rainYr = rainIC.filterDate(d0, d1);
  var nHari  = rainYr.size();
  var img = ee.Image.cat([
    ndviIC.filterDate(d0, d1).mean().multiply(0.0001).rename('ndvi'),
    lstIC.filterDate(d0, d1).mean().multiply(0.02).subtract(273.15).rename('lst_siang'),
    // curah hujan disetahunkan (mm/tahun) agar tahun berjalan (2026) setara
    rainYr.mean().multiply(365).rename('hujan_mm'),
    no2IC.filterDate(d0, d1).mean().multiply(1e6).rename('no2_umol')
  ]);
  var r = img.reduceRegions({collection: kab, reducer: ee.Reducer.mean(), scale: 1000, tileScale: 8});
  return r.map(function (f) { return f.set({tahun: t, hari_hujan_tersedia: nHari}); });
}
var panel = ee.FeatureCollection(TAHUN.map(panelTahun)).flatten();
print('Baris panel (harus 4112):', panel.size());

Export.table.toDrive({
  collection: panel, description: 'satria_panel_2019_2026', folder: FOLDER, fileFormat: 'CSV',
  selectors: ['kode_bps', 'tahun', 'ndvi', 'lst_siang', 'hujan_mm', 'no2_umol', 'hari_hujan_tersedia']
});

// ================== (3) CAHAYA MALAM — SERI KONSISTEN =======================
// VIIRS DNB bulanan terkoreksi stray-light (VCMSLCFG) → median tahunan.
// Satu produk yang sama untuk 2019–2026 agar perbandingan antartahun adil.
var vm = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG');

function viirsTahun(t) {
  var d0 = ee.Date.fromYMD(t, 1, 1), d1 = d0.advance(1, 'year');
  var ic = vm.filterDate(d0, d1).map(function (im) {
    return im.select('avg_rad').updateMask(im.select('cf_cvg').gt(0));
  });
  var nBulan = ic.size();
  var rad = ic.median().max(0);
  rad = rad.where(rad.lt(AMBANG_BG), 0).unmask(0).rename('rad');
  // Kuartal-1 (Jan–Mar) → sesuai periode Susenas Maret
  var q1 = vm.filterDate(d0, d0.advance(3, 'month')).map(function (im) {
    return im.select('avg_rad').updateMask(im.select('cf_cvg').gt(0));
  }).median().max(0);
  q1 = q1.where(q1.lt(AMBANG_BG), 0).unmask(0).rename('rad_q1');
  var img = ee.Image.cat([rad, rad.gt(AMBANG_LIT).rename('lit'), q1]);
  var r = img.reduceRegions({
    collection: kab,
    reducer: ee.Reducer.sum().combine({reducer2: ee.Reducer.mean(), sharedInputs: true}),
    scale: 463.83, tileScale: 8
  });
  return r.map(function (f) { return f.set({tahun: t, n_bulan: nBulan}); });
}
var viirs = ee.FeatureCollection(TAHUN.map(viirsTahun)).flatten();
print('Baris VIIRS (harus 4112):', viirs.size());
print('Jumlah bulan VIIRS per tahun:',
      TAHUN.map(function (t) { return vm.filterDate(t + '-01-01', (t + 1) + '-01-01').size(); }));

Export.table.toDrive({
  collection: viirs, description: 'satria_viirs_bulanan', folder: FOLDER, fileFormat: 'CSV',
  selectors: ['kode_bps', 'tahun', 'n_bulan', 'rad_sum', 'rad_mean', 'lit_mean', 'rad_q1_sum', 'rad_q1_mean']
});

// ============================ CEK VISUAL ====================================
Map.setCenter(118, -2.5, 5);
Map.addLayer(vm.filterDate('2026-01-01', '2026-12-31').select('avg_rad').median(),
             {min: 0, max: 20, palette: ['000004', '3b0f70', '8c2981', 'de4968', 'fe9f6d', 'fcfdbf']},
             'VIIRS 2026 (median bulanan)');
Map.addLayer(accCity, {min: 0, max: 600, palette: ['1a9850', 'fee08b', 'd73027']},
             'Waktu tempuh ke kota (menit)', false);
Map.addLayer(kab.style({color: '56B4E9', fillColor: '00000000', width: 0.5}), {}, 'Batas 514 kab/kota');
