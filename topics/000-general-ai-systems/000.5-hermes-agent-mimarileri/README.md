# 000.5 - Otonom Kodlama Ajanı Mimarileri (Hermes Agent Kalıpları)

**KAT:** claude-code
**SALON:** 000 - General AI Systems
**RAF:** 000.5 - Otonom Kodlama Ajanı Mimarileri

**Kaynak:** Instagram, @theromanknox — "Hermes Agent" carousel (5 görsel), yakalama tarihi 25 Ağustos 2026.
**Kayıt sayfası (tasarımlı Artifact):** https://claude.ai/code/artifact/8a083c81-dec4-4442-8f30-ac9f636d02d9
**Bu RAF'ın amacı:** Tek bir sohbet ajanı yerine göreve özel ajan hatları (pipeline) kurmanın beş kalıbını kayıt altına almak; her kalıbın CELEBIOGLU-ClaudeSkills kütüphanesindeki mevcut karşılığını ve eksik parçayı netleştirmek.

---

## Özet tablo

| # | Kalıp | Repo'daki durumu |
|---|---|---|
| 000.5.1 | Otonom GitHub Mühendisi | Zaten native yetenek (PR'ı yeşile taşı disiplini) |
| 000.5.2 | Kod Tabanı Kâşifi | Mevcut skill'lerle bugün uygulanabilir |
| 000.5.3 | Otonom Test Ajanı | Mevcut skill'lerle bugün uygulanabilir |
| 000.5.4 | Çoklu Ajan DevOps Mühendisi | Parçalar mevcut, ortak orkestrasyon katmanı eksik |
| 000.5.5 | Kendini Geliştiren Ajan | Mevcut skill'lerle bugün uygulanabilir |

---

## 000.5.1 — Otonom GitHub Mühendisi (Autonomous GitHub Engineer)

**Ne yapar:** Bir issue verilir — "login bug'ını çöz" gibi. Ajan kod tabanını tarar, ilgili dosyaları bulur (Explore), değişikliği planlar (Plan), kodu yazar (Implement), test/lint çalıştırır (Test), hataları düzeltir (Fix), tüm kontroller geçene kadar tekrar eder (Iterate) ve son olarak bir Pull Request açar (Create PR).

**Neye yarar:** Dosya arayıp-düzeltip-test edip-PR açma döngüsünü insanın elinden alır; issue'dan PR'a kadar minimum insan müdahalesiyle uçtan uca bir akış sağlar.

**Bu repoda karşılığı:** Claude Code'un kendi "PR'ı yeşile taşı" (drive-to-green) disiplinine birebir denk düşüyor: `subscribe_pr_activity` ile CI/inceleme olaylarını dinleme, kırmızı CI'ı kök nedene indirip düzeltme, küçük review isteklerini uygulama. Ayrıca `engineering-team/skills/ci-cd-pipeline-builder` ile örtüşüyor.

**Nasıl kullanabiliriz:** Yeni bir skill gerekmiyor — bu yetenek zaten kullanılıyor. Tekrar eden basit issue tipleri (typo, lint hatası, tek dosyalık bug) için bu akışı sabitleyen bir `/cs:autonomous-fix <issue-no>` komutu eklemek, tetiklemeyi tutarlı hale getirir.

---

## 000.5.2 — Kod Tabanı Kâşifi (AI Codebase Explorer)

**Ne yapar:** "Authentication logic'i handle et" gibi bir görev verilir. Ajan repoyu keşfedip indeksler, modüller arası bağımlılıkları/ilişkileri çıkarır, kod içinde arama ve izleme yapar, git geçmişini inceler, bir proje/bilgi haritası kurar ve sonucu referanslarla açıklar.

**Neye yarar:** Büyük veya yabancı bir kod tabanına yeni giren birine, ya da bir değişikliğin etkisini önceden görmek isteyen birine — "bunu değiştirirsem ne bozulur?" sorusuna referanslı, güvenilir bir cevap üretir.

**Bu repoda karşılığı:** `engineering/codebase-onboarding` ve `engineering/monorepo-navigator` bu kalıbı neredeyse birebir uyguluyor; `engineering/migration-architect` ve `engineering/dependency-auditor` "etki analizi" ayağını kapatıyor.

**Nasıl kullanabiliriz:** Yeni bir repo/proje eklendiğinde `codebase-onboarding`'i standart ilk adım yapabiliriz; büyük monorepo'larda `monorepo-navigator` ile birleştirip çıkan "impact analysis" çıktısını PR açıklamalarına otomatik ekleyecek bir adım haline getirebiliriz.

---

## 000.5.3 — Otonom Test Ajanı (Autonomous Testing Agent)

**Ne yapar:** Bir modül/fonksiyon verilir — "login fonksiyonunu kontrol et" gibi. Ajan kodu okuyup anlar, amacını çıkarır, normal/sınır/negatif senaryolar içeren testler üretir, izole ortamda çalıştırır, hataları kök nedene indirger, eksik senaryoları kapatan ek testler ekler ve kanıt + düzeltme önerisi içeren bir bug raporu üretir.

**Neye yarar:** Test yazma disiplinini insan hafızasına ve zamanına bağımlı olmaktan çıkarır; özellikle edge-case ve regresyon testlerini insanın atlayabileceği yerlerde sistematik olarak üretir.

**Bu repoda karşılığı:** `engineering/skill-tester` ve `engineering/ship-gate` (89 kontrol / 8 kategori pre-production audit) bu işlevin parçalarını zaten karşılıyor; `engineering/chaos-engineering` "başarısızlık senaryosu üretme" tarafını daha ileri taşıyor.

**Nasıl kullanabiliriz:** `ship-gate`'i her yeni skill/PR için zorunlu bir "otonom test ajanı" kapısı haline getirip, `skill-tester`'ı `skill_review_checklist_runner.py` ile zincirleyerek kod + skill kalitesini tek akışta doğrulayabiliriz.

---

## 000.5.4 — Çoklu Ajan DevOps Mühendisi (Multi-Agent DevOps Engineer)

**Ne yapar:** Deployment sürecini tek bir ajan yerine uzmanlaşmış bir takım izler: Kod/PR İnceleyici, Bağımlılık & Güvenlik Ajanı, CI/CD Hata Analisti, Deployment Log İzleyici. Bu ajanlar ortak bir "işbirliği merkezinde" bulgularını paylaşır, örüntüleri/kök nedeni birlikte bulur, çözüm önerir ve aksiyonda anlaşır.

**Neye yarar:** Tek, genel amaçlı bir ajanın gözden kaçırabileceği çapraz sinyalleri (ör. bir güvenlik açığının CI hatasıyla ilişkisi) uzmanlaşmış ajanların birbirine "el sıkışarak" bulmasını sağlar — bir DevOps ekibinin doğal iş bölümünü taklit eder.

**Bu repoda karşılığı:** Repodaki `context: fork` orkestratör kalıbının (`research-ops/`, `commercial/`, `business-operations/` domain'lerinde kullanılan) DevOps'a uygulanmış hali. Somut karşılıklar: `engineering/security-guidance` (bağımlılık & güvenlik), `engineering-team/skills/incident-response` + `incident-commander` (CI/CD ve olay analizi), `engineering/observability-designer` + `engineering/slo-architect` (log/metrik izleme), `engineering-team/skills/ci-cd-pipeline-builder` (pipeline'ın kendisi).

**Nasıl kullanabiliriz:** Bu dört mevcut skill'i `context: fork` kullanan yeni bir `devops-orchestrator` skill'i altında zincirleyebiliriz — `research-ops/` veya `business-operations/`'da yapıldığı gibi. Reliability Portfolio (Phase 1-4) zaten takımın parçalarını içeriyor; eksik olan tek şey ortak bir "Collaboration Hub" (paylaşımlı bulgu/JSON state) katmanı. **Bu, beş kalıp içinde repoda henüz karşılığı olmayan tek parça.**

---

## 000.5.5 — Kendini Geliştiren Ajan (Self-Improving Developer Agent)

**Ne yapar:** Ajan her sorunu çözdüğünde değişen dosyaları, karşılaşılan hataları, uygulanan çözümleri ve kullanılan testleri kaydeder (Learn & Store). Benzer bir sorun geldiğinde önce hafızasında arar (Memory Retrieval), en iyi eşleşen geçmiş çözümleri sıralayıp plana dahil eder — sıfırdan başlamak yerine. İnsan onayı ve sürekli iyileştirme döngüsü de kalıbın parçası.

**Neye yarar:** Aynı hatanın her seferinde sıfırdan çözülmesini önler; zaman içinde ekibin/ajanın "kurumsal hafızasını" biriktirip hızlanmasını sağlar — tek seferlik bir ajan yerine büyüyen bir ajan.

**Bu repoda karşılığı:** `engineering/llm-wiki` (Karpathy'nin LLM Wiki kalıbı — kalıcı, birbirine bağlı markdown vault) ve `engineering/tc-tracker` (task context tracker + handoff şeması) ile `engineering/handoff`'un (Matt Pocock — oturumlar arası süreklilik) birleşimine çok yakın.

**Nasıl kullanabiliriz:** `tc-tracker`'ın "değişen dosya / hata / çözüm / test" şemasını, `llm-wiki`'nin kalıcı vault'una otomatik yazacak bir köprü kurabiliriz — `research-ops/`'taki `ar_evaluator.py` kalıbı gibi. Her PR/bug çözümünde `tc_update.py` çıktısı wiki-ingestor alt-ajanına akar; böylece "Hermes hafızası" bizim repoda gerçek bir markdown vault olarak birikir.

---

## Sonuç ve sıradaki adım

01, 02, 03 ve 05 numaralı kalıplar mevcut skill'lerin birleşimiyle bugün de uygulanabilir durumda. 04 (Çoklu Ajan DevOps) için eksik olan tek parça, paylaşımlı bir orkestrasyon katmanı (`devops-orchestrator`). İlgilenilen bir kalıp seçilirse tam bir skill paketi (SKILL.md + scripts/ + references/ + assets/) olarak inşa edilebilir.

Kayıt tarihi: 25 Ağustos 2026
