# The Negation Trap — Pelin's Dataset & Scoring Package

**Scope:** This is the data and rule-based answer/scoring component of the group
project. Model selection, model calls, aggregate results, graphs, and the final
video are the other group member's/shared tasks. No model was called here and
no model accuracy has been calculated.

## Çalıştırma (Python 3.10+)

Bu dosyaların bulunduğu klasörde terminali açın. Dış paket gerekmiyor.

```bash
python3 -m unittest discover -s tests -v
python3 dataset_generator.py --split pilot --output-dir data
```

İlk olarak **8 temel soru × 4 koşul = 32 pilot prompt** ile model adlarını,
ayarlarını ve puanlama kuralını arkadaşınızla doğrulayın. Her prompt iki modele
gönderilecekse pilot toplam 64 gerçek model isteği içerir. Henüz bu istekler
yapılmadı. Pilotun sonuçlarını asıl sonuçlara katmayın.

Pilot ve proje planı tamamlanınca asıl seti aynı kurallarla üretin:

```bash
python3 dataset_generator.py --split full --output-dir data
```

Asıl set 56 temel vaka, 8 yön başına 7 vaka, 4 koşulda 224 prompt içerir.
İki modelle 448 gerçek cevap beklenir. Paketteki tam veri seti **aday** veri
setidir: pilot tamamlandıktan sonra onaylanıp sabitlenmelidir. Her koşulun
aynı temel vakalarını kullanın; model cevaplarına bakarak vakaları elemek,
yeniden yazmak veya seçmek yoktur.

## Dosyalar

- `dataset_generator.py`: Tek bir yapılandırılmış vakadan dört eşleşen yazılı
  prompt üretir; yön başına dengeli ve tekrar üretilebilir vakalar seçer.
- `answer_calculator.py`: Metin yorumlamadan yapılandırılmış ilişkilerden
  koordinatları hesaplar ve doğru yönü bulur.
- `scoring.py`: Modelin ham cevabını diline göre normalleştirip cevabın doğruluğunu
  ikili olarak değerlendirir; eksik/geçersiz cevap yanlış kabul edilir.
- `data/pilot_cases.json`, `data/pilot_dataset.csv`: Pilot yapı ve promptlar.
- `data/full_cases.json`, `data/dataset.csv`: Tam deney için aday yapı ve promptlar.
- `tests/`: Birim ve entegrasyon testleri.
- `TEST_RESULTS.txt`: 29 otomatik testin çalıştırma kaydı.
- `DATASET_CHECKSUMS.txt`: Pilot ve aday veri seti SHA-256 özetleri.
- `PROJECT_PLAN.md`: Grup adları, model/ayarları ve pilot doğrulaması henüz
  doldurulacak deney planı.
- `PELIN_REPORT_DRAFT.md`: Pelin'in final README'ye eklenecek İngilizce metni;
  gerçek pilot ve model sonuçlarından sonra güncellenmelidir.

## Arkadaşına gönderilecek CSV arayüzü

Bir satır = bir temel vakanın bir koşuldaki promptu. CSV UTF-8 kullanır.

| Kolon | Açıklama |
| --- | --- |
| case_id | Vakanın değişmeyen ID'si |
| condition | tr_normal / tr_negation / en_normal / en_negation |
| language | tr veya en |
| variant | Normal veya olumsuzluk varyantı |
| prompt | Modele gönderilecek metin; başka bir cevap bilgisi eklemeyin |
| expected_direction | Dilden bağımsız yön kodu: N, NE, E, SE, S, SW, W, NW |
| expected_answer | Geçerli dilde beklenen yön adı |
| trap_direction | Orta ilişkideki olumsuz yön yanlışlıkla pozitif kabul edilirse oluşacak yön kodu |

Her model isteğini bağımsız olarak çalıştır; önceki sorunun cevabını yeni
soruya ekleme. Her gerçek model için model adı/sürümü, koşul, vaka ID'si ve
ham cevabı kaydet. Doğru cevabı modele gönderme.

Puanlama kullanımı:

```python
from scoring import score_answer

result = score_answer(raw_response="doğu", expected_direction="E", language="tr")
print(result)
```

`correct` alanı 1 veya 0'dır. `status` alanı correct, incorrect, invalid veya
missing durumunu belirtir. `normalized_direction` alanı tanınan yön kodudur
veya None'dır. Otomatik değerlendirme sonucunu ham cevabın yerine geçirme;
ham cevap ayrı kaydedilmelidir.

## Mantık ve araştırma sınırı

Her ilişki, bir referans noktasından özne noktasına yapılan bir karelik
hareketi temsil eder. Doğu x ekseninin pozitif, kuzey y ekseninin pozitif
yönüdür. Doğru cevap iki sorgulanan noktanın koordinat farkından gelir.
Normal ve tuzaklı versiyonda doğru konum değişmez; yalnızca ortadaki ilişkinin
ifadesi değişir. Tuzaklı versiyon karşıt yönü olumsuzlayarak doğru yönü açıkça
belirtir.

Burada genel olumsuzluk becerisi veya nedensel bir bilişsel mekanizma
ölçülmez. Tuzaklı cümle normal cümleden uzundur ve yanlış yön kelimesi içerir.
Gözlenen fark, bu özel ifade biçimiyle ilişkilendirilebilir. Veri seti
diagnostic trap_direction değeri hesaplanabilen vakalarla sınırlıdır.
Modelin gerçekten hangi zihinsel yolu kullandığı bilinemez.

## GitHub: yalnızca kendi branch'ine ekle

Var olan GitHub deponu klonla. Bu paketteki dosyaları deponun kök dizinine
kopyala (zip dosyasını depoya ekleme; mevcut .gitignore'u körlemesine
değiştirme). Var olan branch'i kullan ya da ilk defa oluştur.

```bash
git switch dataset-system
# İlk kez oluşturacaksan: git switch -c dataset-system
git status
```

Dosyaları kontrol et ve API anahtarı içermediğinden emin ol. Yalnızca kendi
dosyalarını stage et:

```bash
git add dataset_generator.py answer_calculator.py scoring.py tests/ data/ PROJECT_PLAN.md PELIN_REPORT_DRAFT.md README_PELIN.md TEST_RESULTS.txt DATASET_CHECKSUMS.txt
git commit -m "Implement negation-trap dataset and scoring system"
git push -u origin dataset-system
```

GitHub'da base: main ve compare: dataset-system olan bir Pull Request aç.
Arkadaşını reviewer seç. Onay verilmeden merge etme. Final README ve model
sonuçları grubun diğer işleri tamamlandıktan sonra bir araya getirilecektir.
