# Estado de integración — Peanuts Native

## Alcance

TPOY-FEx integra exclusivamente el motor **Peanuts Native** como submódulo Git:

- Repositorio upstream: https://github.com/igawa6/peanuts-native
- Revisión fijada: `b208b0cc8ca47ddb38acfe956aa6e7a6a07847d2`
- Ruta: `engine/peanuts-native`
- Licencia upstream: GPL-3.0-or-later (consultar también los avisos de componentes incluidos en `android/NOTICE.md`).

No se integra Nx2ARM. No se copia ni combina código de Nx2ARM. El motor upstream se mantiene separado y fijado a una revisión concreta para que la integración sea reproducible.

## Estado comprobado

- [x] Submódulo Git registrado en `.gitmodules`.
- [x] Revisión upstream fijada.
- [x] Workflow de GitHub Actions para comprobar checkout, revisión, licencia y Gradle.
- [x] Validación del motor completada correctamente en GitHub Actions; la ejecución más reciente del commit `7addd1c9e8ebab51e0522353766e4dcd134af08a` terminó en `success`.
- [x] Workflow manual para intentar la compilación del APK de depuración, sin elegir un juego.
- [x] Instalación del SDK endurecida: localización alternativa de `sdkmanager` y comprobación del estado real de aceptación de licencias.
- [ ] Workflow de compilación APK ejecutado.
- [ ] Compilación APK completada y artefacto generado.
- [ ] Selección y prueba de un perfil de juego.
- [ ] Pruebas en dispositivo Android.

Validación de motor: https://github.com/Lixmodz/TPOY-FEx/actions/workflows/peanuts-engine-check.yml

Compilación APK manual: https://github.com/Lixmodz/TPOY-FEx/actions/workflows/peanuts-apk-build.yml

El workflow manual usa macOS, Java 17, .NET 10, Android SDK 36, NDK 28.2.13676358 y CMake 3.22.1. La lista `nxGames` predeterminada del upstream se conserva (perfiles incluidos por Peanuts Native); no se ha fijado ni seleccionado un juego para TPOY-FEx. Construye el stage del empaquetador con `android/ondevice/build.sh <directorio> all`, valida los archivos nativos y Python que Gradle exige (incluidos `libnxpack.so`, `libzbicdec.so`, `libcra.so`, `libdmsh_spvn.so`, `libdmsh_rwspin.so`, `libunoodle.so`, el traductor, SPIRV-Tools y los módulos LZ4/Python) y después ejecuta `assembleDebug` con `-PnxApp=peanuts -PnxGenericHost=true`. Mantiene la lista de perfiles predeterminada del upstream, sin escoger un título para este proyecto. El workflow está activo, pero aún no registra una ejecución; por tanto, no hay APK verificado. La validación ligera del repositorio sí ha pasado, pero no sustituye la compilación del stage nativo ni `assembleDebug`.

## Requisitos reales para compilar el APK upstream

La comprobación de Gradle no equivale a compilar la aplicación. El proyecto Android upstream requiere, entre otras cosas:

- JDK 17.
- Android SDK (el proyecto declara compileSdk 36 y targetSdk 35).
- Android NDK 28.2.13676358.
- CMake 3.22.1.
- ABI arm64-v8a.
- El stage del empaquetador nativo creado mediante `android/ondevice/build.sh`, que se pasa a Gradle con `-PnxPackStage=<ruta>/stage`.

El Gradle upstream comprueba perfiles de juego en `dm/games/<title ID>/game.tsv`. La configuración Peanuts Native trae una lista predeterminada de perfiles, pero eso compilaría el host para muchos títulos, no sería todavía una selección personalizada para este proyecto.

## Decisión pendiente

Todavía no se selecciona ningún juego ni se modifica el motor para un título concreto. Cuando se decida el juego, se podrá limitar `nxGames` al ID de ese perfil y validar su compatibilidad por separado.

No se debe publicar un APK como funcional hasta completar la compilación real y probar el arranque en un dispositivo.
