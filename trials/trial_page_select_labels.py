"""Deneme 13 etiketleri. Puanlamadan önce, hangi kuralın hangi sayfayı seçtiği görülmeden elle yazıldı (2026-11-30).

HAS_PRODUCT: ana sayfasından ayrı bir ürün/hizmet sayfasına bağlantı olan siteler.
Dışarıda kalanlar: narlab.net (açılmıyor), turkai.com ve meddata.com.tr (ürünler ana sayfanın bölümleri).
WRONG: seçildiği kategoriye uymayan sayfalar. SECTOR: sektör sayfaları (katı sayımda yanlış, gevşek sayımda doğru).
"""
HAS_PRODUCT = ["obss.com.tr", "mobiliz.com.tr", "arksigner.com", "bilgeadam.com", "harp.com.tr", "innology.com.tr", "tarla.io",
               "erelbim.com.tr", "tabim.com.tr", "bimetri.com", "jeoit.com", "eskom.com.tr"]
WRONG = {
    "obss.com.tr": {("about", "obss.tech/en/case-studies/bnp-paribas-kyc")},
    "mobiliz.com.tr": {("product", "mobiliz.com.tr/bilgi-toplumu-hizmetleri")},
    "tarla.io": {("product", "tarla.io/pricing?sensors=true")},
    "erelbim.com.tr": {("about", "erelbim.com.tr/kurumsal-egitim-hizmetleri")},
    "jeoit.com": {("product", "evolved.city/projects.html")},
    "eskom.com.tr": {("career", "eskom.com.tr/insan-kaynaklari-modulu.html"), ("product", "eskom.com.tr/cozum-ortaklarimiz.html")},
}
SECTOR = {
    "obss.com.tr": {("product", "obss.tech/en/financial-services")},
    "arksigner.com": {("product", "arksigner.com/sektorler/finans-sektoru"), ("product", "arksigner.com/sektorler/perakende-sektoru")},
}
