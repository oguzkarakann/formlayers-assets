# Form Layers render kalite rehberi (conceptfab.studio referansıyla)

## Onların kalitesini yapan şeyler
1. **Makro, sıkı kadraj.** Tüm ürün değil, tek bir detay: vida, conta, menteşe, kenar. Kadraj objeyi keser.
2. **Tek vurgu rengi.** Nötr malzemeler (fırçalı alüminyum, huş kontrplak, beton, mat gri) + tek doygun renk. Renk her karede aynı detayda (conta, halka).
3. **Gerçekçi malzeme.** Fırçalı/eşmerkezli metal izi, mikro pah, beton gözenekleri. Keskin değil, hafif yuvarlatılmış kenarlar ışığı yakalar.
4. **Yumuşak stüdyo ışığı.** Büyük softbox + karşıdan rim. Arka plan düz, açık, dikişsiz. Sığ alan derinliği (makro lens hissi).
5. **Görselde yazı yok.** Bilgi caption'da. Reels'te sadece ince teknik işaretler.
6. **Reels ritmi.** 7–15 sn, ~1–1,5 sn'de bir kesme. Geçişler hızlı odak bulanıklığı (defocus). İnce kırmızı çerçeveler/köşe işaretleri parçayı "seçer", tam genişlik çizgiler, küçük mono koordinat etiketi. Yavaş push-in.
7. **Seri mantığı.** Aynı form, farklı malzemeler; ya da haftalık özet kolajı. Grid tutarlı görünür.

## Form Layers'a uyarlama (kopya yok)
- Vurgu rengi: Bakır #A4643C (onların kırmızısı yerine). Zemin: Kum/Krem tonlu taş. Metal: sıcak fırçalı alüminyum. Gölge kartları Espresso/Kahve.
- Kendi objelerimiz, kendi konularımız (fillet/chamfer, living hinge, roughness...). Onların ürünlerini, kompozisyonlarını, metinlerini kullanmıyoruz.
- Reels'te etiketler IBM Plex Mono, Espresso kutu + Krem yazı; kapanış kartı Fraunces + Inter. Güvenli alan: üst %12, alt %20 boş.

## Üretim
- Blender 5 (pip `bpy`) + Cycles, AgX Medium High Contrast. Post 1080x1350 @160 sample (~3,5 dk), Reel karesi 1296x2304 @128 (~6 dk).
- `blender_scene.py <out> <hero|macro|edge|top> <WxH> <samples>`; Reel: `reel_compositor.py reel_shots.txt out.mp4`.
