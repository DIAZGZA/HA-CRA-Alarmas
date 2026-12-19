<p align="center">
  <img src="imagenes/logo.png" alt="CRA Receptora for Home Assistant" width="560">
</p>

<h1 align="center">🚨 HA-CRA-Alarmas</h1>

<p align="center">
  Tu propia central receptora de alarmas, dentro de Home Assistant.<br>
  Recibe las señales, te avisa y te guía paso a paso hasta cerrar la incidencia.
</p>

<p align="center">
  <a href="cra_receptora/CHANGELOG.md"><img src="https://img.shields.io/badge/dynamic/yaml?url=https%3A%2F%2Fraw.githubusercontent.com%2FDIAZGZA%2FHA-CRA-Alarmas%2Fmain%2Fcra_receptora%2Fconfig.yaml&query=%24.version&label=versi%C3%B3n&color=0b7fdc" alt="versión"></a>
  <img src="https://img.shields.io/badge/equipos-amd64%20%7C%20aarch64-0a4f9c" alt="equipos: amd64 y aarch64">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencia-MIT-ff8c0f" alt="licencia: MIT"></a>
</p>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/supervisor_app/?app=774dc39b_cra_receptora&repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2FHA-CRA-Alarmas"><img src="https://my.home-assistant.io/badges/supervisor_app.svg" alt="Instalar CRA Receptora en mi Home Assistant"></a>
</p>

<p align="center">
  <a href="#-instalación-rápida">Instalación</a> · <a href="#-cómo-es">Cómo es</a> · <a href="#-qué-recibe">Qué recibe</a> · <a href="cra_receptora/DOCS.md">Manual</a> · <a href="#-qué-debes-saber">Qué debes saber</a>
</p>

<br>

<p align="center">
  <a href="https://www.home-assistant.io"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="imagenes/home-assistant-wordmark-color-on-dark.svg">
    <img src="imagenes/home-assistant-wordmark-color-on-light.svg" alt="Home Assistant" width="260">
  </picture></a>
</p>

---

> [!WARNING]
> **Este proyecto se ha mudado a [ha-bentel-absoluta](https://github.com/DIAZGZA/ha-bentel-absoluta#-cra-receptora).** Las versiones nuevas saldrán allí; instálalo desde esa página.
>
> Si ya la tienes instalada desde aquí, sigue funcionando. Antes de cambiar, lee [qué pasa con tus datos](https://github.com/DIAZGZA/ha-bentel-absoluta#-cra-receptora).

> [!IMPORTANT]
> Es un proyecto personal, **no una central receptora homologada**. Úsalo como complemento: no sustituye a un servicio de seguridad contratado ni avisa a la policía.

## ✨ Qué hace

| | |
|---|---|
| 🚨 **Cola de alarmas** | Ordenadas por prioridad, con el tiempo que llevan esperando |
| ✅ **Plan de acción** | Los pasos que tú decidas, los contactos por orden y una bitácora con la hora de todo |
| 📷 **Cámaras** | Imagen en directo y fotos guardadas al saltar una alarma |
| 🎙️ **Voz** | Un botón para hablar con la casa, por SIP o por teléfono |
| 📡 **Supervisión** | Avisa cuando una central o una cámara dejan de comunicar |
| 📱 **Móvil** | Notificación con la imagen del momento y eventos para automatizaciones |
| 📋 **Histórico** | Todas las señales, también para Excel |
| 🧪 **Simulacros** | Para probarlo sin hacer saltar la alarma |

Nunca arma ni desarma una central.

## 🚀 Instalación rápida

Necesitas Home Assistant OS, con tienda de aplicaciones (antes «complementos»).

**1.** Pulsa el botón, acepta añadir el repositorio y pulsa **Instalar**.

[![Instalar CRA Receptora en mi Home Assistant](https://my.home-assistant.io/badges/supervisor_app.svg)](https://my.home-assistant.io/redirect/supervisor_app/?app=774dc39b_cra_receptora&repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2FHA-CRA-Alarmas)

**2.** Pulsa **Iniciar** y activa **Mostrar en la barra lateral**.

**3.** Abre **CRA**, añade tu primer abonado y pulsa **Simulacro**.

<details>
<summary><b>Si el botón no funciona: añadir el repositorio a mano</b></summary>

1. Abre **Ajustes → Aplicaciones → Tienda de aplicaciones**.
2. En el menú **⋮ → Repositorios**, pega esta dirección:
   ```
   https://github.com/DIAZGZA/HA-CRA-Alarmas
   ```
3. Busca **CRA Receptora** e instálala.

</details>

## 🖥️ Cómo es

**Monitor.** Lo urgente, arriba.

<p align="center">
  <img src="imagenes/monitor.png" alt="Cola de incidencias por prioridad, abonados y últimas señales" width="860">
</p>

**Gestión de una alarma.** Todo lo que necesitas en una pantalla.

<p align="center">
  <img src="imagenes/gestion.png" alt="Plan de acción, contactos, bitácora, fotos y señales de una alarma" width="860">
</p>

<details>
<summary><b>📱 En el móvil, con tema oscuro</b></summary>

<p align="center">
  <img src="imagenes/movil.png" alt="Monitor y gestión de una alarma en el móvil" width="640">
</p>

</details>

<sub>Todos los nombres, teléfonos e imágenes son inventados.</sub>

## 📡 Qué recibe

| Origen | |
|---|---|
| **Alarmas que ya están en Home Assistant** | ✅ |
| **SIA DC-09** con eventos SIA (SIA-DCS) | ✅ TCP y UDP |
| **SIA DC-09** con eventos Contact ID (ADM-CID) | ✅ TCP y UDP |
| **Cifrado AES** de 128, 192 y 256 bits | ✅ |
| **Contact ID por línea telefónica** | ✅ Con Asterisk y un adaptador SIP |
| **Fibro** (Bentel y DSC) | 🧪 En pruebas: entiende los eventos sin cifrar, pero todavía no sabe confirmarlos a la central |

Fibro es un protocolo cerrado y su fabricante no ha publicado cómo funciona.

> [!TIP]
> ¿Tienes una **Bentel Absoluta**? Conéctala con la integración [ha-bentel-absoluta](https://github.com/DIAZGZA/ha-bentel-absoluta) y la receptora recibirá también la zona y el usuario.

```mermaid
flowchart LR
  A["🏠 Alarma en Home Assistant"] --> R
  B["🌐 Central por red<br>SIA DC-09 + AES"] --> R
  C["☎️ Central por teléfono<br>Contact ID"] --> D["Asterisk"] --> R
  R["🚨 CRA Receptora"] --> M["🖥️ Panel web"]
  R --> N["📱 Aviso al móvil"]
  R --> E["⚙️ Automatizaciones"]
```

## 📖 Manual

El [manual](cra_receptora/DOCS.md) explica cómo programar la central, las cámaras, la voz y la línea telefónica. También aparece en la pestaña **Documentación** de la aplicación.

## ⚠️ Qué debes saber

- **Sin luz o sin Internet, no recibe.** Pon Home Assistant y el router en un SAI.
- **Aún no se ha probado con centrales reales.** Está comprobado con una central simulada y un Asterisk real. Si la pruebas con la tuya, cuéntalo en [Issues](https://github.com/DIAZGZA/HA-CRA-Alarmas/issues), sin claves ni números de abonado.
- **Tus datos se quedan en tu Home Assistant.**

## 📄 Licencia

[MIT](LICENSE). Proyecto no oficial, sin relación con Home Assistant, Bentel ni DSC. El nombre y el logotipo de Home Assistant son marcas de la [Open Home Foundation](https://www.openhomefoundation.org).
