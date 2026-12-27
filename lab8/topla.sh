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
    durgun)  echo "kolunuz rahat, hareketsiz durun" ;;
    yuruyus) echo "yerinizde yürüyün, kolunuz doğal salınsın" ;;
    sallama) echo "elinizi hızlıca sağa sola sallayın" ;;
    daire)   echo "kolunuzla havada daire çizin" ;;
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
    echo "Kabloları kontrol edin, bu hareket yeniden kaydedilecek."
  done
done
echo; echo "Tur bitti. Geçerli kayıt sayısı:"
grep ',tamam,' "$KLASOR/kayit_defteri.csv" | cut -d, -f2 | sort | uniq -c
