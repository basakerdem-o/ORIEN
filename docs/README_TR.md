<p align="center">
  <picture>
    <source
      media="(prefers-color-scheme: dark)"
      srcset="images/orien_logo_dark.png"
    >
    <source
      media="(prefers-color-scheme: light)"
      srcset="images/orien_logo_light.png"
    >
    <img
      src="images/orien_logo_light.png"
      alt="ORIEN Logo"
      width="550"
    >
  </picture>
</p>

# ORIEN (v2.0)

*Operational Reasoning & Intelligent Engine Network*

Yapay Zekâ Destekli **Kurumsal Hibrit Karar Zekâsı ve Risk Yönetişimi Platformu**

🇬🇧 *English Version:* [README](../README.md)

---

# Genel Bakış

ORIEN (Operational Reasoning & Intelligent Engine Network), yapılandırılmış kurumsal verileri anlamlı, açıklanabilir ve uygulanabilir iş kararlarına dönüştürmek için tasarlanmış yapay zekâ destekli bir **Kurumsal Hibrit Karar Zekâsı ve Risk Yönetişimi Platformudur**.

Geleneksel analitik araçlardan farklı olarak ORIEN;

- veri yükleme,
- veri doğrulama,
- veri ön işleme,
- istatistiksel analiz,
- makine öğrenmesi,
- risk değerlendirmesi,
- açıklanabilirlik (explainability),
- departman bazlı iş değerlendirmeleri,
- şirket düzeyinde karar zekâsı,
- holding düzeyinde portföy analizi,
- KVKK / GDPR kişisel veri (PII) maskeleme ve prompt injection güvenlik yönetişimi,
- hibrit yapay zekâ sentezi (Groq bulut çıkarımı + Ollama yerel yedekleme),
- etkileşimli yönetici karar kokpiti (`Streamlit`),
- çift dilli (`TR` / `EN`) yönetici yapay zekâ raporlaması,
- ve otomatik rapor üretimi

süreçlerini tek bir birleşik karar destek iş akışı içinde bir araya getirir.

ORIEN yalnızca tekil birimleri analiz etmek yerine, hem **tekil şirketleri** hem de **tüm holding yapılarını** değerlendirebilen eksiksiz bir karar zekâsı hattı (pipeline) sunarak yönetici ekiplerin şeffaf, açıklanabilir ve veriye dayalı stratejik kararlar almasını sağlar.

Modüler mimarisi sayesinde sektörden bağımsızdır ve farklı iş ortamlarına kolayca uyarlanabilir.

---

# Neden ORIEN?

Kurumlar her gün yüksek hacimde operasyonel veri üretir. Ancak bu verileri güvenilir, açıklanabilir ve uygulanabilir kararlara dönüştürmek çoğu zaman birbirinden kopuk araçlar ve manuel yorumlama gerektirir.

ORIEN bu süreci tek bir platformda birleştirerek:

- operasyonel ve finansal verileri analiz eder,
- potansiyel riskleri tespit eder ve skorlar,
- iş departmanlarını bağımsız olarak değerlendirir,
- bir holding yapısı içindeki tüm şirketleri karşılaştırır,
- hassas kişisel ve finansal verileri **KVKK / GDPR PII maskeleme** ve **Prompt Injection koruması** ile güvence altına alır,
- sonuçları hibrit bulut/yerel dayanıklılığa sahip **Açıklanabilir Yapay Zekâ** ile yorumlar,
- stratejik riskleri önceliklendirir,
- hem **etkileşimli bir yönetişim kokpiti** hem de **yönetime hazır otomatik raporlar** üretir.

Temel amaç yalnızca riskleri tespit etmek değil; neden oluştuklarını açıklamak, önceliklendirmek, veri gizliliğini korumak ve karar vericilere güvenilir, şeffaf ve eyleme geçirilebilir içgörüler sunmaktır.

---

# Temel Özellikler

- Modüler ve ölçeklenebilir mimari
- Sektörden bağımsız tasarım
- Uçtan uca Karar Zekâsı (Decision Intelligence) iş akışı
- Etkileşimli **Kurumsal Karar Kokpiti** (`Streamlit` arayüzü)
- Şirket düzeyinde analiz
- Holding düzeyinde portföy analizi
- Çoklu şirket işleme hattı (multi-company pipeline)
- Otomatik veri doğrulama ve ön işleme
- İstatistiksel analiz motoru
- Makine öğrenmesi entegrasyonu
- Kantitatif risk skorlama sistemi
- Açıklanabilir yapay zekâ değerlendirmeleri
- Departman bazlı iş analizi
- **KVKK / GDPR PII Maskeleme Motoru** (TCKN, IBAN, E-posta, Telefon maskeleme)
- **Prompt Injection Guard** çalışma zamanı koruması ve simülatörü
- **Hibrit Yapay Zekâ Mimarisi** (Groq Cloud API + Ollama `qwen2.5:0.5b` yerel fallback)
- AI Context Builder (Bağlam Oluşturucu)
- Prompt Builder (İstem Oluşturucu)
- Response Parser (Yanıt Ayrıştırıcı)
- Report Writer (Rapor Yazıcı)
- Çift dilli (`TR` / `EN`) yapay zekâ destekli yönetici raporlaması
- Markdown, PDF, JSON, TXT ve görsel grafik üretimi
- Model kalıcılığı (`.pkl`)
- Çoklu yapay zekâ sağlayıcı desteği
- Microsoft AI Foundry uyumlu mimari
- Azure, Microsoft Fabric ve Copilot entegrasyonuna hazır altyapı

---

# İş Akışı

    Girdi Verisi (Input Data)
         │
         ▼
    Veri Doğrulama (Data Validation)
         │
         ▼
    Veri Ön İşleme (Data Preprocessing)
         │
         ▼
    Veri Analizi (Data Analysis)
         │
         ▼
    İstatistik Motoru (Statistical Engine)
         │
         ▼
    Makine Öğrenmesi (Machine Learning)
         │
         ▼
    Risk Motoru (Risk Engine)
         │
         ▼
    Karar Motoru (Decision Engine)
         │
         ▼
    Açıklanabilirlik (Explainability)
         │
         ▼
    Şirket İş Değerlendirmeleri (Company Business Evaluations)
         │
         ▼
    Holding Yönetim Değerlendirmeleri (Holding Business Evaluations)
         │
         ▼
    KVKK / GDPR PII Maskeleme & Prompt Injection Guard
         │
         ▼
    AI Context Builder
         │
         ▼
    Prompt Builder
         │
         ▼
    Hibrit AI Analizi (Groq Cloud + Ollama Local Fallback)
         │
         ▼
    Response Parser
         │
         ▼
    Report Writer & Etkileşimli Kokpit
         │
         ├──► Etkileşimli Yönetişim Kokpiti (app.py)
         └──► Markdown • PDF • JSON • TXT • Grafikler

---

# Proje Yapısı

    ORIEN/
    │
    ├── .streamlit/
    │   └── config.toml
    │
    ├── ai/
    │   ├── context_builder.py
    │   ├── prompt_builder.py
    │   ├── response_parser.py
    │   ├── report_writer.py
    │   └── runner.py
    │
    ├── business/
    │   ├── accounting/
    │   ├── finance/
    │   ├── hr/
    │   ├── inventory/
    │   ├── legal/
    │   ├── management/
    │   ├── marketing/
    │   ├── operations/
    │   ├── public_relations/
    │   ├── research_development/
    │   └── runner.py
    │
    ├── data/
    ├── docs/
    │   ├── images/
    │   ├── README_TR.md
    │   ├── System_Architecture.md
    │   └── System_Architecture_TR.md
    │
    ├── engine/
    │   ├── data_loader.py
    │   ├── data_validator.py
    │   ├── preprocessing.py
    │   ├── data_analysis.py
    │   ├── statistics_engine.py
    │   ├── machine_learning.py
    │   ├── risk_engine.py
    │   ├── decision_engine.py
    │   ├── explainability.py
    │   ├── report_generator.py
    │   └── utils.py
    │
    ├── integrations/
    │   ├── groq/
    │   └── microsoft/
    │
    ├── models/
    │   └── orien_risk_model.pkl
    │
    ├── reports/
    │
    ├── .env
    ├── .gitignore
    ├── app.py
    ├── config.py
    ├── main.py
    ├── requirements.txt
    └── README.md

---

# Örnek Veri Seti

| Varlık (Entity) | Gelir (Revenue) | Maliyet (Cost) | Memnuniyet (Satisfaction) | Olay Sayısı (Incidents) |
|---------|--------:|-----:|-------------:|----------:|
| E001 | 42,000 | 30,000 | 92 | 0 |
| E002 | 68,000 | 52,000 | 78 | 1 |
| E003 | 51,000 | 50,000 | 65 | 2 |
| E004 | 83,000 | 90,000 | 48 | 3 |
| E005 | 36,000 | 25,000 | 85 | 1 |

---

# İş Modülleri

ORIEN aşağıdaki iş fonksiyonlarını bağımsız olarak değerlendirebilir:

- Finans (Finance)
- Muhasebe (Accounting)
- Operasyon (Operations)
- İnsan Kaynakları (Human Resources)
- Envanter / Stok (Inventory)
- Hukuk (Legal)
- Pazarlama (Marketing)
- Halkla İlişkiler (Public Relations)
- Araştırma ve Geliştirme (Research & Development)
- Yönetim (Management)

Her modül kendi değerlendirme mantığını uygular; sonuçlar yapay zekâ tarafından yorumlanır ve hem **şirket düzeyinde** hem de **holding düzeyinde** karar alma süreçlerine katkı sağlamak üzere kokpit ekranında canlı olarak sunulur.

---

# Şirket & Holding Zekâsı

ORIEN iki farklı organizasyonel düzeyde karar zekâsı sunar.

## Şirket Düzeyi (Company Level)

Her şirket eksiksiz karar hattı üzerinden bağımsız olarak analiz edilir:

- Veri Doğrulama
- İstatistiksel Analiz
- Makine Öğrenmesi
- Risk Değerlendirmesi
- Departman Değerlendirmeleri
- Açıklanabilirlik
- Yapay Zekâ Önerileri

## Holding Düzeyi (Holding Level)

Tekil şirket analizleri tamamlandıktan sonra ORIEN tüm şirket çıktılarını birleştirerek üst yönetim düzeyinde içgörüler üretir:

- Portföy geneli risk değerlendirmesi
- Şirketler arası karşılaştırma ve sıralama
- Stratejik önceliklendirme
- Yönetici tavsiyeleri
- Holding Yapay Zekâ Raporu

---

# Yapay Zekâ Karar ve Yönetişim Hattı

ORIEN v2.0 içindeki yapay zekâ ve güvenlik katmanı şu adımları izler:

1. İşlenmiş Engine çıktılarını alır.
2. Şirket risk analizini değerlendirir.
3. Departman değerlendirmelerini birleştirir.
4. Holding düzeyindeki bulguları toplulaştırır.
5. Birleşik ve sınırlandırılmış bir AI Bağlamı (Context) oluşturur.
6. **KVKK / GDPR PII Maskeleme** ve **Prompt Injection Guard** politikalarını uygular.
7. Kanıta dayalı kısıtlamalara sahip optimize edilmiş istemler (prompt) üretir.
8. Maskelenmiş bağlamı birincil bulut sağlayıcısına (**Groq**) gönderir; erişim kesintisinde otomatik olarak yerel modele (**Ollama**) geçer.
9. Yapay zekâ yanıtlarını ayrıştırır ve kokpitte canlı yönetici sentezini sunar.
10. Yönetime hazır Markdown, PDF, JSON, TXT ve grafik raporlarını üretir.

---

# Teknoloji Yığını

ORIEN modern veri analitiği, güvenlik yönetişimi ve yapay zekâ teknolojilerini modüler bir mimaride birleştirir.

| Teknoloji | Amaç |
|------------|---------|
| Python | Temel programlama dili |
| Pandas | Veri işleme |
| NumPy | Sayısal hesaplama |
| Scikit-learn | Makine öğrenmesi |
| Joblib | Model kalıcılığı |
| Streamlit | Etkileşimli kurumsal kokpit arayüzü |
| Groq API | Bulut LLM entegrasyonu |
| Ollama (`qwen2.5:0.5b`) | Çevrimdışı yerel LLM yedeklemesi |
| Regex Security Guard | KVKK / GDPR PII maskeleme ve prompt injection koruması |
| Microsoft AI Foundry | Kurumsal yapay zekâ entegrasyon hazırlığı |
| Azure | Bulut dağıtım hazırlığı |
| Microsoft Fabric | Veri platformu entegrasyon hazırlığı |
| Microsoft Copilot | Yapay zekâ destekli iş akışı hazırlığı |

---

# Örnek Çıktı

ORIEN tarafından üretilen örnek analiz özeti:

    ===========================================================
                     ORIEN EXECUTIVE ANALYSIS REPORT
    ===========================================================

    Portfolio Risk Level : MEDIUM
    Companies Analyzed   : 11
    Departments Evaluated: 10

    Risk Distribution
    -----------------
    LOW       : 3
    MEDIUM    : 5
    HIGH      : 2
    CRITICAL  : 1

    Company Summary
    ---------------
    - Company A : Medium Risk
    - Company B : High Risk
    - Company C : Low Risk
    ...

    Department Highlights
    ---------------------
    Finance              : Stable
    Accounting           : Stable
    Operations           : High Attention
    Human Resources      : Normal
    Inventory            : Moderate
    Legal                : Stable
    Marketing            : Moderate
    Public Relations     : Stable
    Research & Development : Moderate
    Management           : Executive Review

    AI Executive Summary
    --------------------
    The holding demonstrates generally stable operational performance.
    Several companies require closer operational monitoring due to elevated
    risk scores. Overall financial indicators remain healthy, while operational
    and customer-related metrics should be prioritized to reduce future risk.

    Strategic Recommendations
    -------------------------
    - Prioritize companies with High and Critical risk.
    - Improve operational efficiency.
    - Increase customer satisfaction initiatives.
    - Continue monitoring financial performance.
    - Review resource allocation across the portfolio.

    ===========================================================

---

# Çıktılar

Analiz tamamlandıktan sonra ORIEN aşağıdaki çıktıları üretir:

- Veri doğrulama sonuçları
- İstatistiksel analiz
- Makine öğrenmesi tahminleri
- Risk değerlendirmeleri
- Açıklanabilirlik sonuçları
- Departman değerlendirmeleri
- Şirket Yapay Zekâ Raporları (`TR` & `EN`)
- Holding Yapay Zekâ Raporu (`TR` & `EN`)
- Yönetici tavsiyeleri
- Etkileşimli kokpit görünümleri
- Markdown raporu
- PDF raporu
- JSON raporu
- TXT raporu
- Eğitilmiş makine öğrenmesi modeli (.pkl)

Üretilen raporlar **reports/** dizininde, eğitilmiş makine öğrenmesi modelleri ise **models/** dizininde saklanır.

---

# Tasarım İlkeleri

ORIEN aşağıdaki temel ilkeler üzerine inşa edilmiştir:

- Modülerlik
- Ölçeklenebilirlik
- Açıklanabilirlik
- Tasarımda Gizlilik (Privacy-by-Design: KVKK / GDPR PII Maskeleme)
- Hibrit Yapay Zekâ Dayanıklılığı (Bulut + Yerel Fallback)
- Sürdürülebilirlik
- Yeniden Kullanılabilirlik
- Sektörden bağımsız mimari
- Kurumsal kullanıma hazır sistem tasarımı
- Yapay zekâ öncelikli (AI-first) geliştirme felsefesi
- Temiz ve okunabilir kod

---

# Yol Haritası

## Tamamlananlar

- Modüler proje mimarisi
- Veri doğrulama sistemi
- Veri ön işleme
- İstatistiksel analiz motoru
- Makine öğrenmesi entegrasyonu
- Risk değerlendirme motoru
- Karar motoru
- Açıklanabilirlik motoru
- Departman bazlı iş değerlendirmeleri
- Şirket düzeyinde yapay zekâ analizi
- Holding düzeyinde portföy analizi
- Yönetici yapay zekâ raporlaması
- AI Context Builder
- Prompt Builder
- Response Parser
- Report Writer
- Groq entegrasyonu ve yerel Ollama yedeklemesi
- KVKK / GDPR PII maskeleme ve Prompt Injection Guard
- Model kalıcılığı
- Markdown rapor üretimi
- PDF rapor üretimi
- JSON rapor üretimi
- TXT rapor üretimi
- Etkileşimli web tabanlı kullanıcı arayüzü ve paneller (`Streamlit` v2.0)
- Microsoft AI Foundry uyumlu mimari

---

## Planlananlar

- Azure Cloud dağıtımı
- Microsoft Fabric entegrasyonu
- Microsoft Copilot iş akışları
- REST API
- Gerçek zamanlı veri kaynakları
- Otomatik model yeniden eğitimi
- Çoklu ajan (Multi-agent) mimarisi
- Ek yapay zekâ sağlayıcıları için genişletilmiş destek

---

# Kurulum

Depoyu klonlayın:

    git clone https://github.com/basakerdem-o/ORIEN.git

Proje dizinine gidin:

    cd ORIEN

Gerekli bağımlılıkları yükleyin:

    pip install -r requirements.txt

Bir `.env` dosyası oluşturun ve gerekli API anahtarını (`GROQ_API_KEY`) ekleyin.

Etkileşimli yönetişim kokpitini (`v2.0`) başlatın:

    streamlit run app.py

Veya toplu kurumsal iş hattını çalıştırın:

    python main.py

---

# Gelecek Geliştirmeler

Planlanan gelecek iyileştirmeler şunlardır:

- Kurumsal Azure dağıtımı
- Microsoft Fabric entegrasyonu
- Microsoft Copilot entegrasyonu
- Gerçek zamanlı akan veri (streaming data) desteği
- Otomatik model yeniden eğitimi
- Çoklu ajan yapay zekâ mimarisi
- Genişletilmiş makine öğrenmesi yetenekleri
- Ek yapay zekâ sağlayıcıları ile entegrasyon

---

# Lisans

Bu proje şu anda özel mülkiyettedir (proprietary). Tüm hakları saklıdır.

---

# Yasal Uyarı

*ORIEN analitik bir karar destek ve risk yönetişimi sistemidir. Üretilen çıktılar, risk skorları ve yapay zekâ önerileri yönetici karar süreçlerine yardımcı olmak amacıyla sunulmaktadır; resmi finansal, hukuki veya aktüeryal denetim görüşü niteliği taşımaz. Platform tarafından tespit edilen istatistiksel korelasyonlar, alana özgü doğrulama yapılmaksızın nedensellik anlamına gelmez.*

---

> *ORIEN bir veri analizi aracından daha fazlasıdır. Yapılandırılmış verileri hem tekil şirketler hem de kurumsal ölçekteki holding yapıları için açıklanabilir, uygulanabilir ve yapay zekâ destekli iş kararlarına dönüştürmek üzere tasarlanmış modüler bir Kurumsal Hibrit Karar Zekâsı ve Risk Yönetişimi Platformudur.*