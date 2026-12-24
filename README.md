# Voron Legacy Studio

Voron Legacy'ni parçaları basmadan önce tarayıcıda gör: ölçüsünü gir, kafasını seç, renklerini dene. CAD programı, kurulum ve güçlü bir bilgisayar gerekmez.

![Voron Legacy Studio](docs/ekran.png)

*In short: a browser preview of the Voron Legacy 3D printer. Set the build volume, enclosure, electronics position, toolhead, Bowden extruder, base extrusion, display position and skirt, then try colours part by part. No CAD software needed. The interface is in Turkish.*

## Açmak

- **İnternetten:** depoda GitHub Pages açıksa `https://samilbrc.github.io/voron-legacy-studio/`
- **Bilgisayarından:** `index.html` dosyasını indirip çift tıkla. Tek dosyadır, internetsiz de çalışır.

Güncel bir Chrome, Edge, Firefox ya da Safari yeterlidir. Seçimlerin yalnızca kendi tarayıcında saklanır.

## Neler yapabilirsin?

| | |
|---|---|
| **Ölçü** | X, Y ve Z'yi ayrı ayrı gir. Baskı alanını ya da gövdenin dış ölçüsünü yazabilirsin, diğeri ve tabla kendiliğinden değişir. |
| **Kabin** | Şeffaf kapılar, yan paneller ve kafanın sığdığı üst başlık ile siyah arka ve alt paneli tak ya da çıkar. |
| **Elektronik** | Arkada (standart) ya da **PCB down**: güç kaynağı ve anakart tabana, eteğin içine yatar, üstlerini siyah plaka kapatır. |
| **Taban profili** | En alttaki dört profil 20 × 20 ya da 40 × 20 olabilir. |
| **Direkt kafa** | Afterburner ya da Stealthburner |
| **Bowden kafa** | Standart Legacy, DownDraft (4010 ya da 5015 fanlı) |
| **Bowden ekstrüder** | M4, Jetpack ya da Nightwatch. Yalnızca Bowden kafa seçiliyken açılır. |
| **Ekran** | Sol, orta ya da sağ |
| **Alt etek** | Voron Trident'in ızgaralı eteğini göster ya da gizle |
| **Renk** | Ana rengi ve vurgu rengini seç. **Kapsamı seç** düğmesine basıp parçalara tıklayarak hangi parçanın hangi renge ait olduğunu belirle. Tek bir parçaya özel renk de verebilirsin. |
| **Profiller** | Gümüş ya da siyah profil seç. Profil kanallarını renkli şeritle kapatıp şeridin rengini değiştirebilirsin. |

## Ölçüler nasıl hesaplanıyor?

[Resmi Voron Legacy yapılandırıcısının](https://vorondesign.com/voron_legacy) formülü kullanılır:

- Gövde genişliği ve derinliği = baskı alanı + 180 mm
- Gövde yüksekliği = baskı yüksekliği + 170 mm (40 × 20 tabanda + 190 mm)

Standart ölçü 230 × 230 × 240 mm baskı alanı ve 410 × 410 × 410 mm gövdedir.

## Bilmen gerekenler

Bu bir **ön izlemedir**, üretim çizimi değildir. Parça kesmeden ve basmadan önce resmi dosyalara bak.

- Standart dışı ölçülerde profiller, miller ve tabla uzatılır, diğer parçalar yerine kaydırılır. Sonuç CAD ile ayrıca doğrulanmadı.
- 230 mm'den dar gövdede arkadaki elektronik kutusu ile güç kaynağı çakışır. Sayfa bunu uyarı olarak gösterir. PCB down'da bu çakışma olmaz.
- PCB down resmi Legacy tasarımında yoktur, buradaki yerleşim bir öneridir. Parçalar 4 mm'lik plakanın altına asılır, etek gizlenemez. Elektronik kutusu ve fanı kullanılmaz, hava etekteki fanlardan gelir. Plakanın delikleri, bağlantı parçaları ve arka eteğin elektrik girişi yuvası bu proje için çizildi ya da gösterilmedi, STL'leri yoktur.
- 40 × 20 taban resmi Legacy tasarımında yoktur. Ekranın sol ve orta konumu da öyledir, bağlantısını kendin çözmen gerekir.
- Voron'un Legacy için resmi kabini yoktur, buradaki bir öneridir. Kapı, menteşe, kol ve klipsler Trident'indir. Paneller, 150 mm'lik üst başlık ve başlığın köşe parçaları bu proje için çizildi. STL'leri yoktur, panel kesmeden önce kendi yazıcında ölç.
- Kabin kapalıyken makara tutucu ile Bowden ekstrüder panele değmemeleri için 10–15 mm dışarı alınır. Bunun için ara parça gerekir. Elektronik arkadaysa arka panel kutunun olduğu yerde kesiktir.
- Elektronik arkadayken kutu ile güç kaynağı kabinin içinde kalır ve kabin ısındıkça onlar da ısınır. Gerçek bir kabinde soğutmayı ayrıca düşün.
- Gövde köşe küpleriyle çizilir. Blind joint gövdenin dış ölçüsü aynıdır.
- Etek 410 mm gövdede Trident 250 parçalarıyla birebir aynıdır. Diğer ölçülerde petekler çoğaltılarak uyarlanır.
- Legacy'nin kendi CAD dosyasında yalnızca standart kafa ve M4 ekstrüder vardır. Diğer kafalar X arabasındaki vida yerlerine göre yerleştirildi, gerçek yazıcıda denenmedi.
- Jetpack aslında hareketli X profiline takılmak için tasarlandı. Legacy'de böyle bir profil olmadığı için burada üst arka profile bağlı gösterilir. Nightwatch, M4 gibi sağ arka direktedir. İki yer de öneridir.
- DownDraft yalnızca Bowden bağlantısıyla gösterilir, çünkü Voron'un CAD dosyasında direkt ekstrüder yoktur. Hotend olarak Revo Voron çizilir.
- Bowden borusunun yolu temsilidir, boyunu buradan ölçme.
- Kayışlar ve kablolar çizilmez. Fanlar ile lastik ayaklar basitleştirilmiştir.
- Kanal şeritleri 6 mm'lik kanallara göre bu proje için çizildi, bütün 20 × 20 profillerin dört yüzünde de gösterilir. Gerçekte bağlantı parçalarının, vidaların ve kabloların geldiği yerlerde kesmen gerekir.

## Geliştirmek

`index.html`, `src/` ve `data/` klasörlerinden üretilir. Değişiklikten sonra (Node.js 20+):

```
npm install
npm run build
```

<details>
<summary>Modeli CAD dosyalarından yeniden üretmek</summary>

[uv](https://docs.astral.sh/uv/) gerekir. STEP dosyalarını `sources/` içine, Trident'in `STLs/Skirt` klasöründeki 250'lik etek STL'lerini alt klasör açmadan `sources/skirt/` içine koy. `work` klasörünü oluştur.

```
uv run --no-project --python 3.12 --with "cadquery-ocp<7.9" --with numpy python tools/extract.py sources/VORON_Legacy_Assembly.step work/legacy.pkl 0.15 0.45
uv run --no-project --python 3.12 --with "cadquery-ocp<7.9" --with numpy python tools/extract.py sources/Afterburner_Assembly.step work/ab.pkl 0.15 0.45
uv run --no-project --python 3.12 --with "cadquery-ocp<7.9" --with numpy python tools/extract.py sources/Stealthburner_CW2_Assembly.step work/sb.pkl 0.15 0.45
uv run --no-project --python 3.12 --with "cadquery-ocp<7.9" --with numpy python tools/extract.py sources/Downdraft_Toolheads.step work/dd.pkl 0.15 0.45
uv run --no-project --python 3.12 --with "cadquery-ocp<7.9" --with numpy python tools/extract.py sources/voron_jetpack.step work/jp.pkl 0.15 0.45
uv run --no-project --python 3.12 --with "cadquery-ocp<7.9" --with numpy python tools/extract.py sources/Nightwatch.step work/nw.pkl 0.15 0.45
uv run --no-project --python 3.12 --with "cadquery-ocp<7.9" --with numpy python tools/extract.py sources/trident_assembly.step work/tri.pkl 0.15 0.45
uv run --no-project --python 3.12 --with numpy --with manifold3d python tools/skirt.py sources/skirt work
uv run --no-project --python 3.12 --with numpy --with fast-simplification python tools/pack.py work data
npm run build
```

Bir parçanın ölçüyle nasıl hareket ettiği `tools/pack.py` içindeki `rule` fonksiyonunda tanımlıdır.

</details>

## Kaynaklar ve lisans

3B modeller VORON Design'ın GPL-3.0 lisanslı depolarından alınıp tarayıcı için sadeleştirildi:
[Voron-Legacy](https://github.com/VoronDesign/Voron-Legacy),
[Voron-Afterburner](https://github.com/VoronDesign/Voron-Afterburner),
[Voron-Stealthburner](https://github.com/VoronDesign/Voron-Stealthburner),
[Voron-Trident](https://github.com/VoronDesign/Voron-Trident),
[voron-downdraft](https://github.com/VoronDesign/voron-downdraft),
[Jetpack-Extruder](https://github.com/VoronDesign/Jetpack-Extruder),
[Pocket-Watch](https://github.com/VoronDesign/Pocket-Watch) (Nightwatch).
Görüntüleyici [three.js](https://threejs.org) (MIT) kullanır.

Bu proje de [GPL-3.0](LICENSE) ile lisanslıdır. VORON Design'ın resmi bir projesi değildir ve onlarla bağlantısı yoktur.