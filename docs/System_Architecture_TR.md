# ORIEN Sistem Mimarisi

## 1. Sistem Genel Bakışı

ORIEN, yapılandırılmış kurumsal verileri doğrulanmış analiz sonuçlarına, risk değerlendirmelerine, açıklanabilir bulgulara, iş değerlendirmelerine ve uygulanabilir yönetici önerilerine dönüştürmek amacıyla geliştirilmiş modüler, uçtan uca bir **Kurumsal Karar Zekâsı (Enterprise Decision Intelligence)** platformudur.

Geleneksel analiz sistemlerinden farklı olarak ORIEN; deterministik analitik, iş zekâsı, açıklanabilirlik ve yapay zekâyı tek bir karar destek mimarisi içerisinde birleştirir.

Platform iki farklı organizasyon seviyesinde karar desteği sağlar:

- Şirket Seviyesi Karar Zekâsı
- Holding Seviyesi Portföy Karar Zekâsı

Her şirket bağımsız olarak analiz edildikten sonra ORIEN, holding genelindeki tüm sonuçları bir araya getirerek şirketleri karşılaştırır, portföy risklerini değerlendirir, stratejik öncelikleri belirler ve yönetici seviyesinde yapay zekâ raporları üretir.

Platform, her modülün açıkça tanımlanmış tek bir sorumluluğa sahip olduğu katmanlı bir mimariyi takip eder. Veri işleme, analitik değerlendirme, iş yorumlama, karar üretimi, açıklanabilirlik, yapay zekâ hazırlığı, yapay zekâ yorumlama ve rapor üretimi tamamen birbirinden ayrılmıştır.

ORIEN belirli bir sektöre bağlı değildir. Analitik ve iş katmanları farklı sektörlere, organizasyon yapılarına ve veri kümelerine kolayca uyarlanabilir.

---

# 2. Güncel İş Akışı

ORIEN'in güncel iş akışı aşağıdaki sırayı takip eder.

```text
Yapılandırılmış Girdi Verisi
            │
            ▼
Veri Yükleme
            │
            ▼
Veri Doğrulama
            │
            ▼
Veri Ön İşleme
            │
            ▼
Veri Analizi
            │
            ▼
İstatistiksel Değerlendirme
            │
            ▼
Makine Öğrenmesi Analizi
            │
            ▼
Risk Değerlendirmesi
            │
            ▼
Karar Üretimi
            │
            ▼
Açıklanabilirlik
            │
            ▼
Şirket İş Değerlendirmeleri
            │
            ▼
Holding İş Değerlendirmeleri
            │
            ▼
AI Context Builder
            │
            ▼
Prompt Builder
            │
            ▼
Yapay Zekâ Modeli
            │
            ▼
Response Parser
            │
            ▼
Report Writer
            │
            ▼
Markdown • PDF • JSON • TXT Raporları
```

Her katman bir önceki aşamanın yapılandırılmış çıktısını kullanır ve karar sürecine yeni analitik kanıtlar ekler.

Deterministik analiz hattı yapay zekâ katmanından tamamen bağımsızdır. Böylece yapay zekâ servisleri kullanılamasa bile tüm analiz sonuçları üretilebilir.

---

# 3. Mimari Katmanlar

ORIEN **beş ana mimari katmandan** oluşur.

---

## 3.1 Veri ve Analitik Katmanı

Verilerin yüklenmesi, doğrulanması, hazırlanması ve analiz edilmesinden sorumludur.

Başlıca bileşenler:

- data_loader.py
- data_validator.py
- preprocessing.py
- data_analysis.py
- statistics_engine.py
- machine_learning.py
- risk_engine.py

Bu katman sonraki tüm bileşenler tarafından kullanılan deterministik analiz sonuçlarını üretir.

---

## 3.2 Karar ve Açıklanabilirlik Katmanı

Analitik kanıtları yapılandırılmış karar önerilerine dönüştürür.

Başlıca bileşenler:

- decision_engine.py
- explainability.py
- report_generator.py

Üretilen çıktılar:

- Risk özetleri
- Karar önerileri
- Açıklanabilirlik raporları
- Makine tarafından okunabilir raporlar

---

## 3.3 İş Zekâsı Katmanı

Analitik sonuçları farklı organizasyonel bakış açılarından yorumlar.

Mevcut iş değerlendirme alanları:

- Muhasebe
- Finans
- İnsan Kaynakları
- Envanter
- Hukuk
- Yönetim
- Pazarlama
- Operasyon
- Halkla İlişkiler
- Araştırma ve Geliştirme

Her değerlendirici aynı karar bağlamını kendi uzmanlık alanı açısından inceler.

Business Runner tüm bu değerlendirmeleri birleştirerek şirket seviyesindeki iş değerlendirmesini oluşturur.

---

## 3.4 Holding Karar Zekâsı Katmanı

Her şirket analiz edildikten sonra ORIEN ikinci bir analiz aşaması gerçekleştirir.

Bu katmanın sorumlulukları şunlardır:

- Şirket karşılaştırmaları
- Portföy risk değerlendirmesi
- Stratejik önceliklendirme
- Şirketler arası içgörü üretimi
- Yönetici önerileri

Bu katman sayesinde ORIEN yalnızca tek bir şirketi analiz eden bir sistem olmaktan çıkar ve kurumsal holding seviyesinde karar desteği sunabilir.

---

## 3.5 Yapay Zekâ Yorumlama Katmanı

Deterministik analiz sonuçlarını yönetici seviyesinde yapay zekâ raporlarına dönüştürür.

Başlıca bileşenler:

- context_builder.py
- prompt_builder.py
- response_parser.py
- report_writer.py
- runner.py

Önceki sürümlerden farklı olarak yapay zekâ süreci artık tüm analitik bulguların ortak bir bağlam (Context) altında toplanmasıyla başlar.

---

# 4. Temel Engine Modülleri

Analitik motor, yapay zekâdan bağımsız olarak deterministik sonuçlar üretir.

---

## data_loader.py

Yapılandırılmış veri kümelerini ORIEN işleme hattına yükler.

Başlıca görevleri:

- Desteklenen veri kümelerini okumak
- Veri kaynağını doğrulamak
- Veriyi tutarlı biçimde döndürmek
- Hata durumlarında açıklayıcı mesajlar üretmek

---

## data_validator.py

Verilerin analiz için uygunluğunu doğrular.

Başlıca görevleri:

- Zorunlu alan doğrulaması
- Veri tipi doğrulaması
- Eksik değer kontrolü
- Yinelenen kayıt tespiti
- Geçersiz değer kontrolü
- Yapısal tutarlılık doğrulaması

Yalnızca doğrulanmış veriler analiz sürecine devam eder.

---

## preprocessing.py

Verileri analiz için uygun hale getirir.

Görevleri:

- Eksik değerlerin işlenmesi
- Kategorik dönüşümler
- Özellik mühendisliği
- Sayısal dönüşümler
- Türetilmiş değişkenlerin oluşturulması
- Gerektiğinde normalizasyon

---

## data_analysis.py

Genel analitik değerlendirmeler üretir.

Başlıca çıktıları:

- Tanımlayıcı özetler
- Operasyonel göstergeler
- Dağılım analizleri
- İlişki analizleri
- Eğilim tespitleri

---

## statistics_engine.py

Karar sürecini destekleyen istatistiksel kanıtları üretir.

Görevleri:

- Tanımlayıcı istatistikler
- Korelasyon analizleri
- Dağılım değerlendirmeleri
- Karşılaştırmalı analizler
- İstatistiksel anlamlılık değerlendirmeleri

---

## machine_learning.py

Uygun durumlarda makine öğrenmesi modellerini uygular.

Başlıca yetenekleri:

- Sınıflandırma
- Tahminleme
- Segmentasyon
- Anomali tespiti
- Model değerlendirmesi
- Çıkarım (Inference)

Eğitilen modeller gerektiğinde Joblib kullanılarak saklanabilir.

---

## risk_engine.py

Kurumsal risk değerlendirmelerini oluşturur.

Üretebileceği çıktılar:

- Risk puanı
- Risk seviyesi
- Destekleyici göstergeler
- Güven metrikleri
- Analitik kanıtlar

---

## decision_engine.py

Analitik kanıtları karar önerilerine dönüştürür.

Olası çıktılar:

- Devam et
- İzle
- İncele
- Araştır
- Yönlendir
- Düzeltici aksiyon uygula

Karar Motoru insan karar vericilerin yerine geçmez; yalnızca karar sürecini destekler.

---

## explainability.py

Her önerinin neden üretildiğini açıklar.

Başlıca görevleri:

- Sonuca etki eden faktörleri belirlemek
- İstatistiksel gerekçeleri sunmak
- Model yorumlarını açıklamak
- İş açısından anlamlandırmak
- İnsan tarafından okunabilir açıklamalar üretmek

---

## report_generator.py

Yapay zekâ yorumlama başlamadan önce deterministik sistem raporlarını oluşturur.

Üretebileceği çıktılar:

- Analitik özetler
- Risk özetleri
- Açıklanabilirlik raporları
- Karar özetleri
- İş değerlendirme sonuçları
- Yapılandırılmış rapor nesneleri

Bu raporlar daha sonra Yapay Zekâ katmanının temel girdisini oluşturur.

---

# 5. İş Zekâsı Mimarisi

İş değerlendirmeleri **iki organizasyon seviyesinde** gerçekleştirilir.

```text
Analitik Sonuçlar
        │
        ▼
Şirket Business Runner
        │
        ├── Muhasebe
        ├── Finans
        ├── İnsan Kaynakları
        ├── Envanter
        ├── Hukuk
        ├── Yönetim
        ├── Pazarlama
        ├── Operasyon
        ├── Halkla İlişkiler
        └── Araştırma ve Geliştirme
        │
        ▼
Birleştirilmiş Şirket Değerlendirmesi
        │
        ▼
Holding Business Runner
        │
        ▼
Portföy Değerlendirmesi
        │
        ▼
Yönetici Karar Bağlamı
```

Her değerlendirici tek bir sorumluluğa sahiptir.

Modüler yapı sayesinde yeni departmanlar veya yeni organizasyonlar mevcut mimari değiştirilmeden sisteme eklenebilir.

---

# 6. Yapay Zekâ Yorumlama Mimarisi

Yapay zekâ katmanı yalnızca deterministik analiz tamamlandıktan sonra çalışır.

```text
Yapılandırılmış ORIEN Çıktıları
        │
        ▼
Context Builder
        │
        ▼
Prompt Builder
        │
        ▼
Yapay Zekâ Modeli
        │
        ▼
Response Parser
        │
        ▼
Report Writer
        │
        ▼
Markdown
PDF
JSON
TXT
Yönetici Raporları
```

### context_builder.py

Engine, Şirket İş Zekâsı ve Holding Karar Zekâsı katmanlarından gelen tüm çıktıları ortak bir yapay zekâ bağlamında birleştirir.

### prompt_builder.py

Hazırlanan bağlamı büyük dil modelleri için optimize edilmiş isteme (prompt) dönüştürür.

### response_parser.py

Yapay zekâ yanıtlarını doğrular ve standart yapıya dönüştürür.

### report_writer.py

Yönetici seviyesinde çoklu çıktı formatlarında rapor üretir.

### runner.py

Yapay zekâ yorumlama sürecinin tamamını koordine eder.

Yapay zekâ yalnızca yorumlama ve raporlamayı güçlendirir. Deterministik analiz sonuçları her zaman yapay zekâdan bağımsız olarak erişilebilir durumda kalır.

---

# 7. Uygulama Koordinasyonu

Uygulamanın giriş noktası:

```text
main.py
```

`main.py`, ORIEN mimarisinin tüm katmanlarını sırasıyla çalıştırarak sistemin tamamını koordine eder.

Başlıca sorumlulukları şunlardır:

- Uygulamayı başlatmak
- Yapılandırılmış veri kümelerini yüklemek
- Engine modüllerini koordine etmek
- Deterministik analiz sürecini yönetmek
- Şirket İş Zekâsı katmanını çalıştırmak
- Holding Karar Zekâsı katmanını başlatmak
- AI Context oluşturma sürecini başlatmak
- Yapay zekâ yorumlama sürecini yürütmek
- Rapor üretimini koordine etmek
- Çoklu çıktı formatlarını yönetmek
- Üst seviye çalışma hatalarını yönetmek
- Tüm iş akışının durumunu kullanıcıya sunmak

Uygulamanın giriş noktası bilinçli olarak minimum düzeyde iş mantığı içerir.

Her sorumluluk ilgili modüle devredilerek ORIEN'in modüler mimarisi korunur ve her bileşen bağımsız olarak test edilebilir.

---

# 8. Temel Tasarım Prensipleri

ORIEN mimarisi aşağıdaki temel prensipler üzerine inşa edilmiştir.

## Modülerlik

Her modül tek ve açık şekilde tanımlanmış bir sorumluluğa sahiptir.

Her bileşen diğerlerinden bağımsız olarak geliştirilebilir, değiştirilebilir ve test edilebilir.

---

## Katmanların Ayrılması

Veri işleme, analitik değerlendirme, iş zekâsı, holding değerlendirmesi, açıklanabilirlik ve yapay zekâ yorumlama tamamen birbirinden ayrılmıştır.

Katmanlar birbirleriyle yalnızca yapılandırılmış çıktılar üzerinden iletişim kurar.

---

## Açıklanabilirlik

Her öneri şeffaf analitik kanıtlarla desteklenmelidir.

Yapay zekâ tarafından oluşturulan raporlar deterministik analizleri destekler ancak onların yerine geçmez.

---

## Sektörden Bağımsızlık

Mimari herhangi bir sektör, organizasyon, ürün veya mevzuata bağımlı varsayımlar içermez.

Bu sayede ORIEN çok farklı iş alanlarına minimum değişiklikle uyarlanabilir.

---

## Ölçeklenebilirlik

Yeni analiz motorları, yeni departmanlar, yeni organizasyonlar, yeni yapay zekâ sağlayıcıları ve yeni raporlama kanalları mevcut mimari yeniden tasarlanmadan sisteme eklenebilir.

---

## Deterministik Çekirdek

Analitik süreç tamamen deterministiktir.

İstatistiksel analizler, risk değerlendirmeleri, iş analizleri ve karar önerileri yapay zekâ devreye girmeden önce oluşturulur.

Yapay zekâ yalnızca yorumlama katmanını güçlendirir.

---

## İnsan Denetimi

ORIEN bir karar destek platformudur.

Nihai karar yetkisi her zaman yetkili insan karar vericidedir.

---

## Hata Şeffaflığı

Geçersiz veri kümeleri, başarısız işlem adımları, erişilemeyen yapay zekâ servisleri veya entegrasyon hataları açık ve anlaşılır hata mesajları üretmelidir.

Sessizce başarısız olan süreçlerden kaçınılır.

---

# 9. Mevcut Yerel Mimari

ORIEN'in mevcut sürümü Python kullanılarak yerel ortamda çalışmaktadır.

```text
Yapılandırılmış Girdi Verisi
            │
            ▼
Python İşleme Hattı
            │
            ▼
Engine Modülleri
            │
            ▼
Karar ve Açıklanabilirlik
            │
            ▼
Şirket İş Zekâsı
            │
            ▼
Holding Karar Zekâsı
            │
            ▼
AI Context Builder
            │
            ▼
Prompt Builder
            │
            ▼
Yapay Zekâ Modeli
            │
            ▼
Response Parser
            │
            ▼
Report Writer
            │
            ▼
Markdown
PDF
JSON
TXT Raporları
```

Yerel mimari; kurumsal bulut ortamına geçmeden önce tüm analitik katmanların geliştirilmesini, test edilmesini ve doğrulanmasını sağlar.

Bugün itibarıyla ORIEN'in temel mimarisindeki tüm ana katmanlar yerel ortamda çalışır durumdadır.

---

# 10. Planlanan Bulut Mimarisi

Bulut mimarisi ORIEN platformunun bir sonraki büyük gelişim adımını oluşturmaktadır.

Planlanan Microsoft ekosistemi aşağıdaki bileşenleri içerebilir.

```text
Harici ve Kurumsal Veri Kaynakları
                    │
                    ▼
Microsoft Fabric
                    │
                    ▼
OneLake
                    │
                    ▼
Data Engineering
                    │
                    ▼
Data Science
                    │
                    ▼
ORIEN Kurumsal Karar Zekâsı Platformu
                    │
                    ▼
Microsoft AI Foundry
                    │
                    ▼
Microsoft Copilot
                    │
                    ▼
Power BI
                    │
                    ▼
Yönetici Karar Paneli
```

Kurumsal mimaride kullanılabilecek bileşenler:

- Microsoft Fabric
- OneLake
- Microsoft AI Foundry
- Azure üzerinde barındırılan uygulama servisleri
- Microsoft Copilot
- Power BI
- GitHub Actions
- Azure DevOps
- Container tabanlı dağıtım
- Kurumsal kimlik doğrulama servisleri

Nihai bulut mimarisi; organizasyonun güvenlik gereksinimlerine, ölçeklenebilirlik hedeflerine ve altyapı tercihlerine göre şekillendirilecektir.

---

# 11. Planlanan Mimari Genişletmeleri

ORIEN'in gelecek sürümlerinde aşağıdaki geliştirmeler planlanmaktadır.

- Microsoft Fabric entegrasyonu
- OneLake bağlantısı
- Microsoft AI Foundry dağıtımı
- Azure bulut dağıtımı
- Microsoft Copilot iş akışları
- Kurumsal gösterge paneli
- REST API
- Gerçek zamanlı veri akışı
- Streaming Analytics
- Otomatik model yeniden eğitimi
- Model sürüm yönetimi
- Çok ajanlı (Multi-Agent) yapay zekâ mimarisi
- Kurumsal kimlik doğrulama
- Merkezi loglama altyapısı
- Otomatik test süreçleri
- Continuous Integration / Continuous Deployment (CI/CD)
- Yapılandırılabilir iş kuralları
- Yeni veri kaynağı entegrasyonları
- İlave yapay zekâ sağlayıcıları

Bu maddeler uzun vadeli mimari hedefleri temsil etmektedir ve mevcut sürümde tamamlanmış özellikler olarak değerlendirilmemelidir.

---

# 12. Mimarinin Mevcut Durumu

ORIEN'in mevcut mimarisi aşağıdaki yetenekleri sunmaktadır:

- Modüler veri işleme hattı
- Deterministik analitik motor
- İstatistiksel değerlendirme
- Makine öğrenmesi entegrasyonu
- Yapılandırılmış risk analizi
- Karar üretimi
- Açıklanabilirlik
- Şirket Seviyesi İş Zekâsı
- Holding Seviyesi Karar Zekâsı
- AI Context Builder
- Prompt Builder
- Yapay zekâ destekli yorumlama
- Response Parser
- Report Writer
- Çoklu rapor formatı desteği (Markdown, PDF, JSON, TXT)
- Eğitilmiş model saklama desteği
- Microsoft AI Foundry uyumlu mimari

ORIEN aktif olarak geliştirilen bir **Kurumsal Karar Zekâsı Platformu**dur.

Platformun sonraki gelişim süreci; bulut dağıtımı, kurumsal entegrasyonlar, gerçek zamanlı analitik, gelişmiş yapay zekâ yetenekleri ve büyük ölçekli üretim ortamına hazırlık üzerine odaklanacaktır.

Bu süreç boyunca ORIEN'in modüler, açıklanabilir ve deterministik mimari yaklaşımı korunmaya devam edecektir.

---

> *ORIEN yalnızca analitik modüllerden oluşan bir sistem değildir. Deterministik analiz, açıklanabilir yapay zekâ, iş zekâsı ve yönetici seviyesinde raporlamayı tek bir mimari altında birleştiren modüler bir Kurumsal Karar Zekâsı Platformudur.*