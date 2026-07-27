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

# ORIEN

*Operational Reasoning & Intelligent Engine Network*

Yapay Zekâ Destekli **Kurumsal Karar Zekâsı Platformu**

🇬🇧 *English Version:* [README](../README.md)

---

# Genel Bakış

ORIEN (Operational Reasoning & Intelligent Engine Network), yapılandırılmış verileri anlamlı, açıklanabilir ve uygulanabilir iş kararlarına dönüştürmek amacıyla geliştirilmiş yapay zekâ destekli bir **Kurumsal Karar Zekâsı (Enterprise Decision Intelligence)** platformudur.

Geleneksel analiz araçlarından farklı olarak ORIEN;

- veri yükleme,
- veri doğrulama,
- veri ön işleme,
- istatistiksel analiz,
- makine öğrenmesi,
- risk değerlendirmesi,
- açıklanabilir yapay zekâ,
- departman bazlı iş değerlendirmeleri,
- şirket bazlı karar zekâsı,
- holding bazlı portföy analizi,
- yönetici seviyesinde yapay zekâ raporlaması,
- ve otomatik rapor üretimini

tek bir karar destek süreci içerisinde birleştirir.

ORIEN yalnızca tek bir şirketi analiz etmekle kalmaz; aynı zamanda **bir holding bünyesindeki tüm şirketleri** birlikte değerlendirerek yöneticilere açıklanabilir, şeffaf ve veri odaklı stratejik karar desteği sunar.

Modüler mimarisi sayesinde belirli bir sektöre bağlı değildir ve farklı iş alanlarına kolayca uyarlanabilir.

---

# Neden ORIEN?

Kuruluşlar her gün büyük miktarda operasyonel veri üretmektedir. Ancak bu verileri güvenilir, açıklanabilir ve uygulanabilir kararlara dönüştürmek çoğu zaman birbirinden bağımsız araçlar ve manuel değerlendirmeler gerektirir.

ORIEN bu süreci tek platform altında birleştirerek;

- operasyonel verileri analiz eder,
- potansiyel riskleri belirler,
- departmanları bağımsız olarak değerlendirir,
- holding bünyesindeki şirketleri karşılaştırır,
- sonuçları Açıklanabilir Yapay Zekâ ile yorumlar,
- stratejik öncelikleri belirler,
- ve yönetici seviyesinde raporlar üretir.

Amaç yalnızca riskleri tespit etmek değil; neden oluştuğunu açıklamak, önceliklendirmek ve karar vericilere güvenilir, şeffaf ve uygulanabilir içgörüler sunmaktır.

---

# Temel Özellikler

- Modüler ve ölçeklenebilir mimari
- Sektörden bağımsız tasarım
- Uçtan uca Karar Zekâsı süreci
- Şirket bazlı analiz
- Holding bazlı portföy analizi
- Çoklu şirket işleme desteği
- Otomatik veri doğrulama ve ön işleme
- İstatistiksel analiz motoru
- Makine öğrenmesi entegrasyonu
- Risk puanlama sistemi
- Açıklanabilir Yapay Zekâ değerlendirmeleri
- Departman bazlı iş analizleri
- AI Context Builder
- Prompt Builder
- Response Parser
- Report Writer
- Yapay zekâ destekli yönetici raporları
- Markdown, PDF, JSON ve TXT rapor üretimi
- Eğitilmiş model saklama desteği (.pkl)
- Çoklu yapay zekâ sağlayıcısı desteği
- Microsoft AI Foundry uyumlu mimari
- Azure, Microsoft Fabric ve Copilot entegrasyonuna hazır altyapı

---

# İş Akışı

```text
Girdi Verisi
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
İstatistik Motoru
      │
      ▼
Makine Öğrenmesi
      │
      ▼
Risk Motoru
      │
      ▼
Karar Motoru
      │
      ▼
Açıklanabilirlik
      │
      ▼
Şirket Bazlı İş Değerlendirmeleri
      │
      ▼
Holding Bazlı İş Değerlendirmeleri
      │
      ▼
AI Context Builder
      │
      ▼
Prompt Builder
      │
      ▼
Yapay Zekâ Analizi
      │
      ▼
Response Parser
      │
      ▼
Report Writer
      │
      ▼
Markdown • PDF • JSON • TXT
```

---

# Proje Yapısı

```text
ORIEN/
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
├── config.py
├── main.py
├── requirements.txt
└── README.md
```

---

# Örnek Veri Seti

| Entity | Revenue | Cost | Satisfaction | Incidents |
|---------|--------:|-----:|-------------:|----------:|
| E001 | 42,000 | 30,000 | 92 | 0 |
| E002 | 68,000 | 52,000 | 78 | 1 |
| E003 | 51,000 | 50,000 | 65 | 2 |
| E004 | 83,000 | 90,000 | 48 | 3 |
| E005 | 36,000 | 25,000 | 85 | 1 |

---

# İş Birimleri

ORIEN aşağıdaki iş fonksiyonlarını bağımsız olarak değerlendirebilir:

- Finans
- Muhasebe
- Operasyon
- İnsan Kaynakları
- Envanter
- Hukuk
- Pazarlama
- Halkla İlişkiler
- Araştırma ve Geliştirme
- Yönetim

Her departman kendi değerlendirme mantığıyla analiz edilir ve sonuçlar hem **şirket bazlı** hem de **holding bazlı** karar süreçlerine katkı sağlar.

---

# Şirket ve Holding Karar Zekâsı

ORIEN iki farklı organizasyon seviyesinde karar zekâsı üretir.

## Şirket Seviyesi

Her şirket bağımsız olarak;

- Veri Doğrulama
- İstatistiksel Analiz
- Makine Öğrenmesi
- Risk Analizi
- Departman Değerlendirmeleri
- Açıklanabilirlik
- Yapay Zekâ Önerileri

adımlarından geçirilir.

## Holding Seviyesi

Tüm şirket analizleri tamamlandıktan sonra ORIEN;

- Portföy genelinde risk değerlendirmesi,
- Şirketler arası karşılaştırmalar,
- Stratejik önceliklendirme,
- Yönetici önerileri,
- Holding Yapay Zekâ Raporu

oluşturur.

---

# Yapay Zekâ Karar Süreci

ORIEN'in yapay zekâ katmanı aşağıdaki adımları izler:

1. Engine çıktıları alınır.
2. Şirket risk analizleri değerlendirilir.
3. Departman analizleri birleştirilir.
4. Holding seviyesindeki bulgular toplanır.
5. Ortak bir AI Context oluşturulur.
6. Optimize edilmiş Prompt hazırlanır.
7. Seçilen yapay zekâ sağlayıcısına gönderilir.
8. Yanıtlar ayrıştırılır (Response Parser).
9. Markdown, PDF, JSON ve TXT formatlarında yönetici raporları oluşturulur.

---

# Teknoloji Yığını

ORIEN modern veri analizi ve yapay zekâ teknolojilerini modüler bir mimari altında bir araya getirir.

| Teknoloji | Amaç |
|-----------|------|
| Python | Ana geliştirme dili |
| Pandas | Veri işleme |
| NumPy | Sayısal hesaplamalar |
| Scikit-learn | Makine öğrenmesi |
| Joblib | Model saklama |
| Groq API | Yapay zekâ entegrasyonu |
| Microsoft AI Foundry | Kurumsal yapay zekâ altyapısı |
| Azure | Bulut altyapısı |
| Microsoft Fabric | Veri platformu entegrasyonu |
| Microsoft Copilot | Yapay zekâ destekli iş akışları |

---

# Örnek Çıktı

ORIEN tarafından oluşturulan örnek değerlendirme:

```text
===========================================================
            ORIEN YÖNETİCİ ANALİZ RAPORU
===========================================================

Portföy Risk Seviyesi : ORTA
Analiz Edilen Şirket : 11
Değerlendirilen Departman : 10

Risk Dağılımı
-------------
DÜŞÜK      : 3
ORTA       : 5
YÜKSEK     : 2
KRİTİK     : 1

Şirket Özeti
------------
• Şirket A : Orta Risk
• Şirket B : Yüksek Risk
• Şirket C : Düşük Risk
...

Departman Özeti
---------------
Finans                  : Kararlı
Muhasebe                : Kararlı
Operasyon               : Yakın Takip
İnsan Kaynakları        : Normal
Envanter                : Orta Risk
Hukuk                   : Kararlı
Pazarlama               : Orta Risk
Halkla İlişkiler        : Kararlı
Araştırma & Geliştirme  : Orta Risk
Yönetim                 : Yönetici İncelemesi

Yapay Zekâ Özeti
----------------
Holding genelinde operasyonel performans istikrarlı görünmektedir.
Bununla birlikte bazı şirketlerde artan risk skorları nedeniyle
operasyonel süreçlerin yakından izlenmesi önerilmektedir.
Finansal göstergeler genel olarak olumlu olsa da operasyonel
iyileştirmeler gelecekte oluşabilecek risklerin azaltılmasına katkı sağlayacaktır.

Stratejik Öneriler
------------------
• Yüksek ve Kritik risk seviyesindeki şirketlere öncelik verin.
• Operasyonel süreçleri iyileştirin.
• Müşteri memnuniyetini artıracak aksiyonlar planlayın.
• Finansal performansı düzenli olarak takip edin.
• Kaynak dağılımını holding genelinde yeniden değerlendirin.

===========================================================
```

---

# Çıktılar

Analiz tamamlandıktan sonra ORIEN aşağıdaki çıktıları üretir:

- Veri doğrulama sonuçları
- İstatistiksel analizler
- Makine öğrenmesi tahminleri
- Risk değerlendirmeleri
- Açıklanabilirlik çıktıları
- Departman değerlendirmeleri
- Şirket Yapay Zekâ Raporları
- Holding Yapay Zekâ Raporu
- Yönetici önerileri
- Markdown raporu
- PDF raporu
- JSON raporu
- TXT raporu
- Eğitilmiş makine öğrenmesi modeli (.pkl)

Oluşturulan raporlar **reports/** klasöründe, eğitilen makine öğrenmesi modelleri ise **models/** klasöründe saklanır.

---

# Tasarım Prensipleri

ORIEN aşağıdaki temel prensipler doğrultusunda geliştirilmiştir:

- Modülerlik
- Ölçeklenebilirlik
- Açıklanabilirlik
- Sürdürülebilirlik
- Yeniden kullanılabilirlik
- Kurumsal mimari yaklaşımı
- Yapay zekâ odaklı sistem tasarımı
- Temiz ve okunabilir kod yapısı

---

# Yol Haritası

## Tamamlanan

- Modüler proje mimarisi
- Veri doğrulama sistemi
- Veri ön işleme
- İstatistik motoru
- Makine öğrenmesi entegrasyonu
- Risk analiz motoru
- Karar motoru
- Açıklanabilirlik (Explainability)
- Departman bazlı iş değerlendirmeleri
- Şirket bazlı yapay zekâ analizi
- Holding bazlı portföy analizi
- Yönetici seviyesinde yapay zekâ raporlaması
- AI Context Builder
- Prompt Builder
- Response Parser
- Report Writer
- Groq entegrasyonu
- Model saklama desteği (.pkl)
- Markdown raporu oluşturma
- PDF raporu oluşturma
- JSON raporu oluşturma
- TXT raporu oluşturma
- Microsoft AI Foundry uyumlu mimari

---

## Planlanan

- Azure Cloud üzerinde dağıtım
- Microsoft Fabric entegrasyonu
- Microsoft Copilot iş akışları
- Web tabanlı kullanıcı arayüzü
- REST API
- Gerçek zamanlı veri kaynakları
- Etkileşimli yönetici panelleri
- Otomatik model yeniden eğitimi
- Çok ajanlı (Multi-Agent) mimari
- Yeni yapay zekâ sağlayıcılarının entegrasyonu

---

# Kurulum

Projeyi klonlayın:

```bash
git clone https://github.com/USERNAME/ORIEN.git
```

Proje dizinine girin:

```bash
cd ORIEN
```

Gerekli bağımlılıkları yükleyin:

```bash
pip install -r requirements.txt
```

`.env` dosyasını oluşturun ve gerekli API anahtarlarını ekleyin.

Projeyi çalıştırın:

```bash
python main.py
```

---

# Gelecek Geliştirmeler

Planlanan geliştirmeler arasında şunlar bulunmaktadır:

- Azure Cloud üzerinde kurumsal dağıtım
- Microsoft Fabric entegrasyonu
- Microsoft Copilot entegrasyonu
- Etkileşimli yönetici panelleri
- Web tabanlı yönetim arayüzü
- Gerçek zamanlı veri akışı
- Otomatik model yeniden eğitimi
- Çok ajanlı (Multi-Agent) yapay zekâ mimarisi
- Gelişmiş makine öğrenmesi yetenekleri
- Yeni yapay zekâ sağlayıcılarının entegrasyonu

---

# Lisans

Bu proje şu anda özel mülkiyete tabidir. Tüm hakları saklıdır.

---

> *ORIEN yalnızca bir veri analiz aracı değildir. Hem bireysel şirketleri hem de kurumsal holding yapılarını açıklanabilir, uygulanabilir ve yapay zekâ destekli stratejik kararlara dönüştürmek amacıyla tasarlanmış modüler bir Kurumsal Karar Zekâsı Platformudur.*