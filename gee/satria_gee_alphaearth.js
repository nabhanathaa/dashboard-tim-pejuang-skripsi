/******************************************************************************
 * SATRIA — Fitur "foundation model" citra satelit: Google AlphaEarth Foundations
 * Dataset : GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL (Google & Google DeepMind, CC-BY 4.0)
 *           tiap piksel 10 m = vektor embedding 64 dimensi (A00–A63) yang meringkas
 *           deret waktu optik, radar, LiDAR, iklim, dsb. dalam satu tahun.
 * Output  : 2 CSV ke Google Drive folder 'SATRIA_GEE'
 *   (1) satria_ae_rata_2024.csv      — rata-rata embedding per kab/kota (luas)
 *   (2) satria_ae_penduduk_2024.csv  — rata-rata embedding tertimbang penduduk (tempat orang tinggal)
 * Cara    : tempel → Run → Tasks → RUN kedua tugas (±10–30 menit).
 ******************************************************************************/
var ASSET_ID = 'projects/teknbigdata/assets/kabkota_514_gee';
var FOLDER   = 'SATRIA_GEE';
var kab = ee.FeatureCollection(ASSET_ID).select(['kode_bps']);
print('Jumlah kab/kota (harus 514):', kab.size());

var ic = ee.ImageCollection('GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL').filterDate('2024-01-01', '2025-01-01');
print('Ubin embedding 2024 yang mencakup dunia:', ic.size());
var emb = ic.mosaic();
var BANDS = emb.bandNames();
print('Band embedding (harus 64):', BANDS.size());

// (1) rata-rata luas, skala 300 m
var rata = emb.reduceRegions({collection: kab, reducer: ee.Reducer.mean(), scale: 300, tileScale: 16});
Export.table.toDrive({collection: rata, description: 'satria_ae_rata_2024', folder: FOLDER, fileFormat: 'CSV',
  selectors: ee.List(['kode_bps']).cat(BANDS).getInfo()});

// (2) rata-rata tertimbang penduduk (GPWv4.11 2020, 1 km)
var pop = ee.ImageCollection('CIESIN/GPWv411/GPW_Population_Count')
  .filter(ee.Filter.date('2020-01-01', '2020-12-31')).first().select('population_count').unmask(0).rename('pop');
var wimg = emb.multiply(pop).addBands(pop);
var tw = wimg.reduceRegions({collection: kab, reducer: ee.Reducer.sum(), scale: 1000, tileScale: 16});
var pw = tw.map(function (f) {
  var p = ee.Number(f.get('pop')).max(1);
  var d = ee.Dictionary.fromLists(BANDS.map(function (b) { return ee.String('P').cat(ee.String(b).slice(1)); }),
                                  BANDS.map(function (b) { return ee.Number(f.get(b)).divide(p); }));
  return ee.Feature(null, d).set('kode_bps', f.get('kode_bps'));
});
Export.table.toDrive({collection: pw, description: 'satria_ae_penduduk_2024', folder: FOLDER, fileFormat: 'CSV',
  selectors: ee.List(['kode_bps']).cat(BANDS.map(function (b) { return ee.String('P').cat(ee.String(b).slice(1)); })).getInfo()});

// pratinjau: 3 dimensi embedding sebagai RGB
Map.setCenter(118, -2.5, 5);
Map.addLayer(emb, {min: -0.3, max: 0.3, bands: ['A01', 'A16', 'A09']}, 'AlphaEarth 2024 (A01/A16/A09)');
