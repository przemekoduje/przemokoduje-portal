# przemokoduje-portal — Nadrzędny Hub Ekosystemu `przemokoduje.com`

Niezależny projekt odpowiadający za stronę startową **`https://przemokoduje.com`**, routing całej domeny w Firebase Hosting oraz centralne składanie pakietu produkcyjnego z równorzędnych aplikacji składowych:

- **Speakling** (`../AI-english_buddy`) → `/speakling`, `/speakling/mobile/`
- **KeepGoals** (`../keepGoals`) → `/keepgoals/`
- **AgentOS** (`../BiuraNieruchomosci_AI`) → przekierowania `/agent`, `/agentos` → `https://agent.przemokoduje.com`

## Struktura

- `public/` — jedyne źródło prawdy strony startowej (`index.html`, `przemokoduje-favicon.png`, `przemokoduje-wordmark.jpg`, `favicon.png`)
- `firebase.json` & `.firebaserc` — jedyna konfiguracja hostingu domeny `przemokoduje.com` (`speakling-live-temp` + `przemokoduje-online`)
- `scripts/assemble-and-verify.py` — składa czysty katalog `dist/` ze wszystkich aplikacji i weryfikuje integralność
- `scripts/deploy.sh` — publikuje złożony pakiet na Firebase Hosting (obsługuje też `--dry-run`)

## Komendy

```bash
# Podgląd lokalny strony głównej
python3 -m http.server 4000 --directory public --bind 127.0.0.1

# Weryfikacja paczki bez publikacji
./scripts/deploy.sh --dry-run

# Wdrożenie na produkcję (przemokoduje.com)
./scripts/deploy.sh
```
