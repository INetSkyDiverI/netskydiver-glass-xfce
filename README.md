# NetSkyDiver Glass XFCE

**Version 1.1.0 · NetSkyDiver**

Tema XFCE in vetro blu fumé, con pannelli e menu animati, icone in rilievo per tutte le applicazioni e le categorie del menu, font NetSkyDiver Mono, sfondi spaziali e un profilo portabile con due pannelli.

![Desktop XFCE](screenshots/desktop.png)

![Menu XFCE](screenshots/menu.png)

## Installazione

Scarica la [release 1.1.0](https://github.com/INetSkyDiverI/netskydiver-glass-xfce/releases/tag/v1.1.0) per la tua distribuzione. È necessario un desktop XFCE con GTK 3.

| Distribuzione | Comando |
| --- | --- |
| Debian, Ubuntu, Mint | `sudo apt install ./netskydiver-glass-xfce_1.1.0-1_all.deb` |
| Arch Linux e derivate | `sudo pacman -U ./netskydiver-glass-xfce-1.1.0-1-any.pkg.tar.zst` |
| Slackware 15.0 | `su -c 'installpkg netskydiver-glass-xfce-1.1.0-noarch-1_netsky.txz'` |

Slackware richiede XFCE, GTK3, Python 3, PyGObject, Pillow, fontconfig e il tema di icone Adwaita installati; `installpkg` non risolve le dipendenze automaticamente. Il profilo usa solo i plugin XFCE disponibili sul sistema.

### Installazione per il singolo utente (qualsiasi distribuzione)

Estrai il sorgente e dalla sua cartella esegui `./install.sh`. Non richiede privilegi di root. Prima di attivare il tema, assicurati di avere GTK 3, Python 3, PyGObject, Pillow, fontconfig e `gtk-update-icon-cache`. Per installare e attivare direttamente, usa `./install.sh --apply`. Con un percorso XDG personalizzato, usa lo stesso ambiente anche per l'attivazione.

## Attivazione

Da **Impostazioni → Aspetto → Stile**, scegli **NetSkyDiver Glass XFCE**; nella scheda Icone scegli il tema omonimo. Il comando di applicazione genera anche la variante **NetSkyDiver Glass XFCE (full menu)** con le icone delle applicazioni installate. Per applicare stile, icone e sfondo da terminale, esegui come utente della sessione XFCE:

```sh
netskydiver-glass-xfce apply
```

Dopo aver installato nuove applicazioni, esegui `netskydiver-glass-xfce refresh-icons` per aggiornare le icone. La generazione richiede PyGObject e Pillow e usa le risorse grafiche già presenti sul sistema.

Per avere anche il layout originale a due pannelli adattato a una nuova installazione, usa `netskydiver-glass-xfce apply --panel`. Verranno salvate le precedenti impostazioni e i lanciatori. Il pannello superiore contiene il menu, le finestre, le aree di lavoro, il vassoio e l'orologio. Il dock inferiore contiene lanciatori portabili per file manager, browser, terminale e impostazioni. Se un plugin opzionale manca, il profilo lo salta.

`netskydiver-glass-xfce apply --wallpaper nebulosa.jpg` cambia lo sfondo; `--no-wallpaper` conserva quello corrente. I file possono anche essere selezionati da XFCE → Impostazioni del desktop. Su un desktop appena avviato potrebbe essere necessario scegliere una prima volta lo sfondo dalle impostazioni.

Se hai installato da sorgente e `~/.local/bin` non è nel PATH, usa `~/.local/bin/netskydiver-glass-xfce`.

## Ripristino e disinstallazione

Esegui `netskydiver-glass-xfce restore` come utente della sessione XFCE per ripristinare aspetto, sfondo e profilo pannelli precedenti, poi rimuovi il pacchetto con il gestore della distribuzione. Se hai usato l'installazione utente, dalla cartella estratta esegui `./uninstall.sh`.

## Sfondi originali

![Orbita](wallpapers/orbita.jpg)

![Nebulosa](wallpapers/nebulosa.jpg)

## Compilazione

Da Debian, `python3 packaging/build_release.py` genera tutti i pacchetti, il sorgente e i checksum (richiede GNU tar, dpkg-deb, zstd, xz). Arch: scarica `PKGBUILD` e l'archivio sorgente nella stessa directory, quindi esegui `makepkg -si`. Slackware: scarica SlackBuild e sorgente nella stessa directory e lancia lo SlackBuild come root.

Il tema è basato su Adwaita per GTK 3, con decorazioni personalizzate di menu e pannelli. I pacchetti sono indipendenti dall'architettura. I test grafici sono eseguiti su XFCE Debian; resta da effettuare il collaudo nativo di Arch e Slackware.

## Licenze

Codice e script originali: MIT. Font: SIL Open Font License 1.1. Vedi [CREDITS.md](CREDITS.md).
