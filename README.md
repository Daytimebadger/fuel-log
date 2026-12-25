# Brandstof (Fuel Log)

A phone-first fuel log: add your cars (make, model and year fill in tank size and fuel), scan fuel slips and odometer photos, and see L/100 km, distance and spend.

- **Private:** logs and photo reading stay on the phone (browser storage). Photos are never uploaded. This repo holds only the app.
- **Photo reading:** bundled [Tesseract.js](https://github.com/naptha/tesseract.js) (Apache-2.0) runs offline on the phone. Slips are cleaned up and parsed with South African slip rules (ULP 93/95, Diesel 10/50/500ppm labels such as ULS, D50). Odometers are read from the lit digits, checked against the last reading, and the reader learns from every correction you save (station spellings, fuel labels, misread dash digits per car).
- **Price notice:** `prices.json` holds the next SA fuel price change (net pump change in cents, levies included). A scheduled check updates it around the 20th (forecast) and before the first-Wednesday change (official).
- **Missed slips:** more than 900 km between fills is flagged and left out of L/100 km.

Install: open the GitHub Pages link in Safari, then Share → Add to Home Screen. Works offline after the first open.

Build after changing `index.html` or `cars.js`: `python3 build.py` (updates the offline cache version and icons).
