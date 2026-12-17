# HA-CRA-Alarmas

**CRA Receptora** es una aplicación (antes «addon») que convierte tu Home Assistant en una receptora de alarmas propia. Recibe las señales de tus centrales, las guarda y las muestra en una página web.

![Cola de incidencias](imagenes/monitor.png)

![Gestión de una alarma](imagenes/gestion.png)

## Qué recibe

| Origen | Estado |
|---|---|
| **SIA DC-09** con eventos SIA (SIA-DCS) | Sí, TCP y UDP |
| **SIA DC-09** con eventos Contact ID (ADM-CID) | Sí, TCP y UDP |
| Cifrado AES de 128, 192 y 256 bits | Sí |
| Contact ID por línea telefónica, con Asterisk y un adaptador SIP | Sí |
| Alarmas que ya están en Home Assistant | Sí |
| **Fibro** (Bentel y DSC) | **No.** Solo graba los mensajes para estudiarlos |

Fibro es un protocolo cerrado y su fabricante no ha publicado cómo funciona. Una Bentel Absoluta puede usarse a través de Home Assistant, con la integración [ha-bentel-absoluta](https://github.com/DIAZGZA/ha-bentel-absoluta).

## Qué hace

- Ordena las alarmas en una cola por prioridad, como una central receptora.
- Guía cada incidencia con su plan de acción, sus contactos y una bitácora.
- Enseña las cámaras de Home Assistant y guarda fotos cuando salta una alarma.
- Permite hablar con la casa por SIP o por teléfono.
- Avisa cuando una central deja de comunicar.
- Pone nombre a zonas, usuarios y áreas.
- Guarda el historial y lo exporta para Excel.
- Avisa al móvil y lanza eventos para tus automatizaciones.
- Tiene simulacros y modo de mantenimiento.

Nunca arma ni desarma una central.

## Instalar

1. En Home Assistant, abre **Ajustes → Aplicaciones → Tienda de aplicaciones**.
2. En el menú de los tres puntos, elige **Repositorios** y añade `https://github.com/DIAZGZA/HA-CRA-Alarmas`.
3. Instala **CRA Receptora**, iníciala y activa **Mostrar en la barra lateral**.

El manual está en [DOCS.md](cra_receptora/DOCS.md).

## Importante

Es un proyecto personal, no una central receptora homologada. No sustituye a un servicio de seguridad contratado ni avisa a la policía. Si se van la luz o Internet donde está instalada, deja de recibir.

## Licencia

MIT
