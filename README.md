# Wprowadzenie

**Face Invaders** to dynamiczna gra zręcznościowa typu *vertical shooter*, będąca humorystyczną wariacją na temat klasycznych gier arcade. Gracz steruje postacią <img src="img/happy.png" width="20">
, której zadaniem jest obrona przed spadającymi z góry przeciwnikami <img src="img/angry.png" width="20">.

Aplikacja oferuje pełne doświadczenie rozgrywki, włączając w to system zapisu najlepszych wyników, konfigurowalne ustawienia (dźwięk, język, grafika) oraz różnorodne urozmaicenia w postaci power-upów i efektów cząsteczkowych. Gra została zaprojektowana z myślą o płynności (60 FPS) i responsywności.

# Struktura projektu

Projekt został podzielony na logiczne moduły i katalogi z zasobami. Poniżej przedstawiono drzewo plików:

- Katalog główny:

  - *face_invaders.py*: Główny plik wykonywalny zawierający pętlę gry, logikę stanów (*GameState*), klasy obiektów oraz obsługę zdarzeń. Zawiera pełną dokumentację klas i funkcji.
  - *face_invaders.db*: Baza danych SQLite przechowywująca historię wyników (tworzona automatycznie).
  - *settings.json*: Plik konfiguracyjny z ustawieniami użytkownika (tworzony automatycznie).

- **img/** (Zasoby graficzne):

  - *happy.png*: Tekstura gracza.
  - *angry.png*: Tekstura przeciwnika (używana również w animowanym tle).
  - *missile.png*, *bubble.png*: Elementy pocisków i otoczki power-upów.
  - *rockets.png*, *time_stop.png*, *heart.png*, *flash.png*: Ikony power-upów.
  - *\*\_acquisition.png/jpg*: Efekty wizualne po zebraniu power-upa.

- **sounds/** (Zasoby dźwiękowe):

  - *bgm.mp3*, *menu.mp3*, *game_over.mp3*: Ścieżki muzyczne dla różnych stanów gry.
  - *shoot.wav*, *hit.wav*, *explosion.wav*: Efekty dźwiękowe walki.
  - *\*\_acquisition.wav/mp3*: Dźwięki zbierania bonusów.
  - *error.wav*, *miss.wav*, *oof.wav*: Dźwięki interfejsu i zdarzeń negatywnych.

# Zastosowane technologie

Projekt wykorzystuje język **Python** oraz bibliotekę **Pygame**, co zapewnia wysoką wydajność w przetwarzaniu grafiki 2D i obsługę multimediów.

Kluczowe rozwiązania programistyczne:

- **SQLite3:** Lokalna baza danych do trwałego przechowywania tabeli wyników (*highscores*).
- **JSON:** Serializacja danych do zapisu i odczytu ustawień gry (głośność, język, nazwa gracza).
- **System cząsteczek:** Autorski system generujący efekty wizualne (wybuchy, iskry) przy kolizjach.
- **Maszyna stanów:** Wykorzystanie *Enum* do zarządzania przejściami między ekranami (Menu -\> Gra -\> Pauza -\> Koniec).
- **System lokalizacji:** Słownik *TRANSLATIONS* obsługujący dynamiczną zmianę języka (PL/EN) w czasie rzeczywistym.

<img src="documentation/code_solutions.png" alt="Fragmenty kodu" width="600">

# Opis funkcji i mechanika gry

## Rozgrywka i sterowanie

Celem gry jest zestrzelenie jak największej liczby przeciwników i przetrwanie jak najdłużej. Gracz posiada 3 życia (reprezentowane przez serduszka). Gdy przeciwnik spadnie na dół ekranu, gracz traci życie. Gra kończy się, gdy przeciwnik dotknie gracza lub gdy graczowi skończą się wszystkie życia.

Sterowanie:

- **Ruch:** Strzałki (Lewo/Prawo) lub klawisze *A* / *D*.
- **Strzał:** Spacja, *W* lub Strzałka w górę.
- **Pauza:** Klawisz *ESC*.

**Mechanika amunicji:** Gracz posiada limit pocisków (*max_bullets*), który zwiększa się wraz z poziomem trudności. Próba strzału przy pustym magazynku skutkuje sygnałem błędu i wizualnym ostrzeżeniem.

<img src="documentation/player_movement.png" alt="Kod ruchu gracza" width="500">

## System power-upów

Co określony czas (*POWERUP_SPAWN_INTERVAL*) na planszy pojawiają się bonusy w bąbelkach. Dotknięcie bąbelka aktywuje efekt:

<table>
<tbody>
<tr class="odd">
<td>Ikona</td>
<td>Nazwa</td>
<td>Działanie</td>
</tr>
<tr class="even">
<td><img src="img/rockets.png" width="40" /></td>
<td>Rakiety</td>
<td><p>Zmienia amunicję na rakiety wybuchowe, które zadają obrażenia obszarowe (niszczą wielu wrogów naraz).</p>
<p><img src="documentation/rockets_effect.png" width="500" /></p></td>
</tr>
<tr class="odd">
<td><img src="img/time_stop.png" width="40" /></td>
<td>Zatrzymanie czasu</td>
<td><p>Spowalnia wszystkich przeciwników o 70% na określony czas. Tło zmienia kolor na granatowy.</p>
<p><img src="documentation/time_stop_effect.png" width="500" /></p></td>
</tr>
<tr class="even">
<td><img src="img/heart.png" width="40" /></td>
<td>Serce</td>
<td><p>Przywraca 1 utracone życie (maksymalnie do 3).</p>
<p><img src="documentation/heart_effect.png" width="500" /></p></td>
</tr>
<tr class="odd">
<td><img src="img/flash.png" width="40" /></td>
<td>Flash</td>
<td><p>Zwiększa prędkość poruszania się gracza o 50%.</p>
<p><img src="documentation/flash_effect.png" width="500" /></p></td>
</tr>
</tbody>
</table>

## Poziomy trudności i punktacja

Gra dynamicznie zwiększa poziom trudności co określony czas (*LEVEL_INCREASE*). Z każdym nowym poziomem:

<img src="documentation/level_increase_code.png" alt="Zwiększanie poziomu trudności" width="400">

- Wzrasta prędkość spadania przeciwników.
- Skraca się czas między pojawieniem się kolejnych wrogów.
- Zwiększa się limit amunicji gracza oraz jego prędkość (aby wyrównać szanse).

# Instrukcja użytkownika

Poniżej przedstawiono szczegółową instrukcję poruszania się po interfejsie gry Face Invaders, obejmującą wszystkie dostępne ekrany i opcje konfiguracji.

## Krok 1: Uruchomienie gry i menu główne

Po pominięciu lub obejrzeniu ekranu powitalnego z pulsującym tytułem, zostaniesz przeniesiony do menu głównego z animowanym tłem spadających przeciwników.

<img src="documentation/menu.png" alt="Menu główne" width="600">

Dostępne opcje:

- **Graj:** Rozpoczyna nową rozgrywkę.
- **Nazwa gracza:** Pozwala wprowadzić pseudonim, pod którym zapisywane będą wyniki.
- **Tabela wyników:** Wyświetla listę 10 najlepszych graczy (pobieraną z bazy danych).
- **Ustawienia:** Konfiguracja opcji audiowizualnych i języka.
- **Wyjdź:** Zamyka aplikację.

## Krok 2: Zmiana nazwy gracza

Aby Twoje rekordy mogły być poprawnie zapisywane w tabeli wyników, możesz ustawić swój własny pseudonim.

1.  W menu głównym kliknij przycisk **Nazwa gracza**.
2.  Zostaniesz przeniesiony do okna z polem tekstowym.
3.  Użyj klawiatury, aby wpisać swój pseudonim. Możesz używać klawisza *Backspace* do usuwania znaków. Maksymalna długość nazwy to 20 znaków.
4.  Kliknij przycisk **Zapisz** (lub naciśnij klawisz *Enter*), aby zatwierdzić. Jeśli zmienisz zdanie, kliknij **Powrót** (lub naciśnij *ESC*), by anulować.

<img src="documentation/name_change.png" alt="Ekran zmiany nazwy" width="600">

## Krok 3: Konfiguracja gry (Ustawienia)

Ekran ustawień pozwala na dostosowanie parametrów gry do własnych preferencji. Wszystkie zmiany są automatycznie zapisywane do pliku *settings.json*.

<img src="documentation/settings.png" alt="Ekran ustawień" width="600">

Dostępne parametry:

- **Głośność muzyki:** Suwak regulujący głośność muzyki w tle (np. w menu czy podczas rozgrywki). Przesuń zielony pasek, aby zmienić wartość (od 0% do 100%).
- **Głośność efektów:** Suwak odpowiadający za głośność dźwięków wybuchów, strzałów, zbierania power-upów czy otrzymywania obrażeń.
- **Język:** Dwa przyciski (PL / EN). Aktywny język jest podświetlony na zielono. Wybór natychmiastowo aktualizuje wszystkie teksty w grze.
- **Efekty cząsteczkowe:** Przełącznik (WŁ / WYŁ). Wyłączenie efektów (kolor czerwony) wyłącza renderowanie cząsteczek przy wybuchach i kolizjach, co może pomóc zwiększyć wydajność na słabszych komputerach.

## Krok 4: Tablica wyników

Face Invaders zapisuje Twoje najlepsze podejścia w lokalnej bazie danych SQLite.

1.  Kliknij **Tabela wyników** w menu głównym.
2.  Ekran wyświetla 10 najlepszych wyników (Top 10), posortowanych malejąco.
3.  Dla wyróżnienia, trzy pierwsze miejsca są kolorowane (żółty dla 1. miejsca, srebrny dla 2. i brązowy dla 3.). Pozostałe pozycje są białe.
4.  Tabela przechowuje Twoją nazwę, zdobyty wynik punktowy oraz dokładną datę i godzinę rozegrania partii.
5.  Aby wyjść, kliknij przycisk **Powrót** na dole ekranu.

<img src="documentation/leaderboard.png" alt="Tabela wyników" width="600">

## Krok 5: Rozgrywka i interfejs (HUD)

Podczas samej gry musisz unikać przeciwników i strzelać do nich, dbając jednocześnie o zapas amunicji i życia.

<img src="documentation/gameplay.png" alt="Widok rozgrywki" width="600">

Znaczenie elementów interfejsu (HUD):

- **Lewy górny róg:** Aktualny **wynik** punktowy. Zwiększa się po każdym trafieniu przeciwnika. Trafienie rakietą w wielu wrogów punktuje za każdego z nich.
- **Lewy dolny róg:** Numer obecnego **poziomu** oraz wskaźnik **amunicji**. Wskaźnik pokazuje, ile strzałów Ci zostało względem maksymalnej pojemności. Gdy magazynek będzie pusty, ikona zacznie migać na czerwono, a przy próbie strzału usłyszysz sygnał błędu.
- **Prawy górny róg:** Pasek zdrowia w postaci **serduszek**. Masz maksymalnie 3 życia. Utrata życia powoduje krótką animację „pękania" serduszka, które zmienia kolor na szary.
- **Prawa strona (poniżej serc):** Kiedy zbierzesz jakiegoś power-upa (np. Rakiety lub Zatrzymanie czasu), w tym miejscu pojawi się jego ikona oraz ubywający pasek czasu trwania efektu.

## Krok 6: Ekran pauzy

Rozgrywkę można w każdej chwili zatrzymać, aby odpocząć lub zmienić ustawienia.

1.  Podczas gry naciśnij klawisz *ESC* na klawiaturze.

2.  Gra, czas i muzyka zostaną wstrzymane, a na ekranie pojawi się napis **PAUZA**.

3.  Masz do wyboru 4 opcje:

    - **Wznów:** Powrót do gry (możesz też ponownie nacisnąć *ESC*).
    - **Restartuj:** Rozpoczyna obecną grę od nowa, resetując wynik do zera.
    - **Ustawienia:** Pozwala zmienić np. głośność, bez wychodzenia do głównego menu.
    - **Wróć do menu:** Natychmiastowo przerywa grę (wynik nie jest zapisywany!) i wraca do ekranu startowego.

<img src="documentation/pause_menu.png" alt="Pauza" width="600">

## Krok 7: Ekran końca gry

Gra kończy się w momencie, gdy zderzysz się z przeciwnikiem lub gdy przepuścisz wrogów na dół ekranu tyle razy, że stracisz wszystkie 3 serduszka.

<img src="documentation/game_over.png" alt="Koniec gry" width="600">

Po przegranej:

1.  Muzyka z gry ucichnie, usłyszysz dźwięk porażki, a w tle zacznie grać dedykowana muzyka końcowa (*game_over.mp3*).
2.  Twój wynik zostanie **automatycznie zapisany** w bazie danych pod Twoją nazwą gracza.
3.  Na środku ekranu zobaczysz podsumowanie: ostateczny wynik oraz swój pseudonim.
4.  Możesz kliknąć **Zagraj ponownie**, aby od razu rozpocząć kolejną partię, lub **Wróć do menu**, aby wyjść do ekranu głównego (np. by sprawdzić, czy trafiłeś do Top 10 w tabeli wyników).

# Planowany rozwój aplikacji

Projekt w wersji 4.0 jest uznawany za stabilny i grywalny. Ewentualne przyszłe aktualizacje mogą obejmować:

- Dodanie nowych typów przeciwników (np. strzelających).
- Wprowadzenie walk z bossami co 10 poziomów.
- Obsługę sterowania padem.
- Rozbudowę bazy danych o statystyki (np. celności i czasu gry).
