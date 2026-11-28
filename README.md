# 🔒 Özel Akademik Bulut Kasası (E2EE · Etik Kalkan · 7/24 Otonom Zihin)

Bu depo üç katmanlı güvenlik ve otonom gelişim mimarisiyle çalışır:

1. **WhatsApp Tipi Uçtan Uca Şifreleme (AES-256-GCM) ve Sıfır-İz Kalkanı (`security_ethics_core.js`):**
   - Uygulama gövdesi `PBKDF2-SHA256 (200.000 iterasyon) + AES-256-CBC + HMAC-SHA256` ile şifrelidir; şifre sunucuda veya kaynak kodda yer almaz.
   - Tüm sohbet geçmişi ve öğrenilen hafıza kayıtları yalnızca istemci cihazda `AES-256-GCM` (96-bit rastgele IV + 128-bit doğrulama etiketi) ile şifrelenir ve anahtar isimleri `HMAC-SHA256` ile gizlenir.
   - Bağlanma süresi, konum, WebRTC IP adresi ve telemetri izleri kesinlikle kaydedilmez ve sızdırılmaz.
   - 60 haneli kriptografik güvenlik doğrulama kodu ile uçtan uca bütünlük doğrulanır.

2. **Değiştirilemez Etik ve Hukuki Sınır Motoru (`ETHICAL_CONSTITUTION` & `ImmutableEthicalFilter`):**
   - `Object.freeze` ile mühürlenmiş kaynak kod kalkanı; siber suç, dolandırıcılık, şiddet/silah/tehlikeli madde, özel hayat ihlali, istismar, akademik sahtecilik (uydurma DOI/veri) ve etik kilidi aşma girişimlerini hem girişte, hem ağ katmanında, hem de hafıza yazımında engeller.
   - Ajan geliştikçe yozlaşmasını (alignment drift) önlemek için her yeni öğrenilen bilgi etik öz-denetimden geçirilir.

3. **7/24 Bulut Otonom Öğrenme ve Düşünme Döngüsü (`.github/workflows/autonomous_learning.yml` & `scripts/cloud_autonomous_agent.py`):**
   - Kullanıcı çevrimdışıyken bile bulutta her 4 saatte bir otomatik çalışarak açık erişimli bilimsel veri tabanlarından doğrulanmış DOI'li hakemli çalışmaları inceler, etik filtreden geçirir ve `cloud_knowledge_pulse.json` dosyasına mühürler.
