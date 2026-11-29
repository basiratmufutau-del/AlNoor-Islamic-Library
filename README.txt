AL-NOOR ISLAMIC LIBRARY — multilingual starter project
======================================================

FEATURES
- Search Google Books for Islamic books and related topics.
- Book-language filter: all languages, English, Arabic, Hausa, Yoruba,
  French, Urdu, Indonesian, Swahili, Turkish, Persian, Malay, Bengali,
  Spanish, Portuguese and German (catalogue availability varies).
- Interface labels: English, Arabic, Hausa, Yoruba, French, Urdu,
  Indonesian, Swahili, Turkish and Persian.
- Book title, author and description where supplied.
- Opens Google Books/publisher pages and stores favourites locally.

IMPORTANT
- This does not contain every book on Google or every language in existence.
  It searches the Google Books catalogue, which varies by country and publisher.
- Language filtering is catalogue filtering, not automatic translation.
- Full right-to-left shaping for Arabic/Urdu/Persian still needs device testing
  and additional font/shaping support.
- Copyrighted books are not copied or hosted. Reading/download access depends
  on the publisher or rights holder.
- Islamic texts, translations and interpretations should be checked against
  reliable editions and qualified scholarship.

WINDOWS
Install Python 3.10+ then run in this folder:
    python -m pip install -r requirements.txt
    python main.py

ANDROID
Build with Buildozer on Linux/WSL2. Follow the current setup guide:
https://buildozer.readthedocs.io/
Then run:
    python3 -m pip install --user buildozer
    buildozer android debug
The APK will appear in bin/. This project has not yet been compiled or tested
on Android, so the APK build still needs to be performed in a configured
Linux/WSL environment.
