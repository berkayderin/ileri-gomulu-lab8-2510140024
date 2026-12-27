#!/usr/bin/env bash
# Bir tur kayıt: dört hareketin her birinden bir tane, 30'ar saniye.
# Kullanım:  ./topla.sh kisi1 ["not"]      (en az 3, tercihen 5 kez çalıştırın)
set -uo pipefail
cd "$(dirname "$0")"
KISI=${1:?"Kullanım: ./topla.sh kisi1 [not]"}
ACIKLAMA=${2:-}
SURE=${SURE:-30} PORT=${PORT:-/dev/serial0} KLASOR=${KLASOR:-veri}

tarif() {
  case $1 in
    durgun)  echo "breadboard elinizde, hiç kıpırdatmayın" ;;
    yuruyus) echo "yerinizde yürüyün, dizlerinizi kaldırın, eliniz de sallansın" ;;
    sallama) echo "hızlıca sağa sola sallayın (yaklaşık 10 cm, saniyede 2-3 kez)" ;;
    daire)   echo "tabak büyüklüğünde (20 cm) daireler çizin, saniyede 1 tur" ;;
  esac
}

for hareket in durgun yuruyus sallama daire; do
  while true; do
    echo; read -rp "$hareket: $(tarif "$hareket"). Hazır olunca Enter: " || exit 1
    python veri_topla.py --etiket "$hareket" --kisi "$KISI" --not "$ACIKLAMA" \
      --sure "$SURE" --port "$PORT" --klasor "$KLASOR"
    kod=$?
    [ $kod -eq 0 ] && break
    [ $kod -eq 2 ] || exit $kod           # 2: hatalı kayıt, yeniden dene
    echo "Bu hareket yeniden kaydedilecek."
  done
done
echo; echo "Tur bitti. Geçerli kayıt sayısı:"
grep ',tamam,' "$KLASOR/kayit_defteri.csv" | cut -d, -f2 | sort | uniq -c
