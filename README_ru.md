<p align="center">
  <img src="assets/logo.png" width="160" alt="Alioth-CI logo">
</p>
<h1 align="center">Alioth-CI</h1>
<p align="center"><b>Одно устройство. Одно ядро. Ноль лишнего.</b></p>
<p align="center">Ядро с KernelSU + SUSFS для POCO F3 / Redmi K40 (alioth), форк <a href="https://github.com/JackA1ltman/NonGKI_Kernel_Build_2nd">JackA1ltman/NonGKI_Kernel_Build_2nd</a>.</p>

<p align="center">
  <a href="README.md">English</a> | Русский | <a href="README_cn.md">中文说明</a> | <a href="Supported_list.md">Список поддержки</a> | <a href="https://github.com/JackA1ltman/NonGKI_Kernel_Build_2nd/wiki">Wiki (оригинал)</a>
</p>
<p align="center">
  <img alt="GitHub Actions Workflow Status" src="https://img.shields.io/github/actions/workflow/status/Floorys/Alioth-CI/build-release.yml?branch=mainline&style=for-the-badge">
  <img alt="GitHub Downloads (all assets, latest release)" src="https://img.shields.io/github/downloads/Floorys/Alioth-CI/latest/total?style=for-the-badge">
  <img alt="GitHub License" src="https://img.shields.io/github/license/Floorys/Alioth-CI?style=for-the-badge">
</p>

> [!NOTE]
> Форк [JackA1ltman/NonGKI_Kernel_Build_2nd](https://github.com/JackA1ltman/NonGKI_Kernel_Build_2nd) (версия 2.0), полностью переделанный под **Xiaomi Poco F3 (`alioth`, 4.19)**.  
> Лишние устройства удалены — добавлены интерактивные переключатели функций в GitHub Actions и переводы workflow на **английский** и **русский** языки.

---

### О проекте

Репозиторий предназначен для автоматической сборки Non-GKI ядра `4.19` для **Xiaomi Poco F3 (`alioth`)** через **GitHub Actions** с упаковкой в `AnyKernel3` и (опционально) автоматической публикацией в **GitHub Releases**.

> [!IMPORTANT]
> Проект распространяется по лицензии [GPLv3](LICENSE).
>
> Разрешается:
> - Делать форк и использовать для личной сборки ядер
> - Ставить Star и участвовать в развитии проекта
> - Делиться собранными образами в открытом виде и бесплатно
>
> Запрещается:
> - Использовать проект для оказания платных услуг
> - Вести коммерческую деятельность без согласия авторов

---

### Поддерживаемые ядра (Poco F3 / `alioth`)

Подробная таблица параметров — в [Supported_list.md](Supported_list.md).

1. **LineageOS (`sm8250`)** — [`LineageOS/android_kernel_xiaomi_sm8250`](https://github.com/LineageOS/android_kernel_xiaomi_sm8250)
   - Ветки: `lineage-24.0`, `lineage-23.2`, `lineage-22.2`, `lineage-21`
   - Компилятор: AOSP Clang (`lineage-20.0`), `LD=ld.lld LLVM=1 LLVM_IAS=1`
   - Фикс-патч SUSFS: [`Patches/Patch/poco_f3_susfs_fixed.patch`](Patches/Patch/poco_f3_susfs_fixed.patch)
   - Поддерживает: **Все патчи**, включая SUSFS, NoMount, KPM, Re:Kernel, BBG, Droidspaces, VPNHide, fgetpriority, RTL8812AU.
2. **E404 (`sm8250`)** — [`kvsnr113/xiaomi_sm8250_kernel_e404`](https://github.com/kvsnr113/xiaomi_sm8250_kernel_e404)
   - Ветки: `main`, `main-bpf`, `a17`, `staging`, `personal`, `personal-test` (+ остальные ветки)
   - Компилятор: LLVM/Clang `22.1.3`, `LD=ld.lld LLVM=1 LLVM_IAS=1`
   - Фикс-патч SUSFS: [`Patches/Patch/poco_f3_e404_susfs_fixed.patch`](Patches/Patch/poco_f3_e404_susfs_fixed.patch)
   - Ограничения: ❌ **KPM не поддерживается** (структуры kallsyms/set_memory удалены автором ядра).
3. **Butterfly Kernel (`sm8250`)** — [`rezadinosaurus/android_kernel_qcom_sm8250`](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250)
   - Автор: rezdino / Rezadinosaurus (проект Butterfly 🦋)
   - Ветки: `lineage-latte` (для AOSP/CLO прошивок) и `lineage-mocca` (для MIUI/HyperOS прошивок)
   - Компилятор: **GNU GCC** (`aarch64-linux-gnu-gcc`), ветки оптимизированы строго под GCC
   - Дефконфиг: `vendor/alioth_defconfig`
   - Особенности:
     - ✅ **NoMount встроен в ядро** автором из коробки (`CONFIG_NOMOUNT=y`).
     - ✅ **KPM полностью поддерживается** (`set_memory.h`, `CONFIG_MODULES=y`, `CONFIG_KALLSYMS_ALL=y`).
     - ❌ **SUSFS не поддерживается** (патч конфликтует с кодом ядра; используйте встроенный **NoMount**).

---

### 📊 Матрица совместимости патчей для ядер Poco F3

| Патч / Функция (Workflow Option) | LineageOS (`sm8250`) | E404 (`sm8250`) | Butterfly / Rezadinosaurus (`sm8250`) | Примечания |
|---|:---:|:---:|:---:|---|
| **KernelSU** (`kernelsu_fork`) | ✅ Все форки | ✅ Все форки | ✅ Все форки | BakaSU, Next, SukiSU-Nova, xxKSU, rsuntk |
| **SUSFS (v2.4.0)** (`susfs_enable`) | BakaSU / Next | BakaSU / Next | ❌ **Не поддерживается** | В Butterfly конфликт патча; используйте **NoMount** |
| **NoMount** (`nomount_enable`) | ✅ Поддерживается | ✅ Поддерживается | ✅ **Встроен в ядро** | В Butterfly Kernel `CONFIG_NOMOUNT` встроен автором |
| **KPM (Kernel Patch Module)** (`kpm_enable`) | ✅ Поддерживается | ❌ **Не поддерживается** | ✅ **Поддерживается** | В E404 удалены структуры KPM; в Butterfly работает |
| **Re:Kernel** (`rekernel_enable`) | ✅ Поддерживается | ✅ Поддерживается | ✅ Поддерживается | Требует cgroup v2 freezer (есть во всех 3 ядрах) |
| **fgetpriority** (`fgetpriority_enable`) | ✅ Поддерживается | ✅ Поддерживается | ✅ Поддерживается | Скрытие вызова `getpriority` от приложений |
| **VPNHide Next** (`vpnhide_enable`) | ✅ Поддерживается | ✅ Поддерживается | ✅ Поддерживается | Сокрытие VPN-интерфейса от приложений |
| **Baseband Guard (BBG)** (`bbg_enable`, `bbg_boot`) | ✅ Поддерживается | ✅ Поддерживается | ✅ Поддерживается | Защита модема + запрет перезаписи `boot` |
| **Droidspaces (LXC/Docker)** (`droidspaces_enable`) | ✅ Поддерживается | ✅ Поддерживается | ✅ Поддерживается | Пространства имён и cgroup для контейнеров |
| **RTL8812AU USB Wi-Fi** (`rtl8812au_enable`) | ✅ Поддерживается | ✅ Поддерживается | ✅ Поддерживается | Встроен в ядро (built-in 88XXau / Monitor Mode) |
| **Отключение LTO/CFI** (`disable_lto_cfi`) | ✅ Поддерживается | ✅ Поддерживается | ✅ Поддерживается | Отключает LTO_CLANG / LTO_GCC / CFI |
| **Компилятор / Toolchain** | **AOSP Clang** (20.0) | **LLVM/Clang** (22.1.3) | **GNU GCC** (aarch64-linux-gnu) | Butterfly собирается строго через GNU GCC |

---

### Доступные Workflow (EN и RU)

В репозитории оставлено ровно **2 сценария** — на английском и русском языках:

| Сценарий | Язык | Файл | Описание |
|---|---|---|---|
| Build and Release Kernel (EN) | English | [build-release.yml](.github/workflows/build-release.yml) | Сборка LineageOS, E404, Rezadinosaurus или всех ядер + релиз |
| Сборка и релиз ядра (RU) | Русский | [build-release-ru.yml](.github/workflows/build-release-ru.yml) | Сборка LineageOS, E404, Rezadinosaurus или всех ядер + релиз |

- Еженедельная автосборка (`schedule`) в [build-release.yml](.github/workflows/build-release.yml) собирает все три ядра с настройками по умолчанию и публикует релиз, если все сборки прошли успешно.

---

### Интерактивные переключатели при запуске

При нажатии **Run workflow** можно настроить сборку галочками и выпадающими списками:

- **Цель / ветка**: выбор ядра (`all` — все три, `lineageos`, `e404` или `rezadinosaurus`) и нужной ветки.
- **Менеджер KernelSU (`kernelsu_fork`)**: `bakasu` (по умолчанию), `next`, `xxksu`, `rsuntk`, `sukisu`.
- **Multi-Manager (`multi_manager`)**: поддержка нескольких менеджеров для **BakaSU** (`BakaSU + Official KSU + KowSU`).
- **SUSFS (`susfs_enable`)**: встроенные патчи скрытия рута/модулей (`v2.4.0`).  
  > Для LineageOS и E404 доступны `bakasu` и `next`. При выборе `next` с SUSFS используется [Non-GKI адаптация sidex15](https://github.com/sidex15/KernelSU-Next/tree/legacy-susfs-v2), закреплённая на конкретном коммите. Для `xxksu`, `rsuntk` и `sukisu` снимите галочку SUSFS. В Butterfly SUSFS отключается автоматически.
- **NoMount (`nomount_enable`)**: подмена путей без монтирования.
- **Baseband Guard (`bbg_enable` / `bbg_boot`)**: защита разделов (и опциональная блокировка записи в `boot`-раздел).
- **Re:Kernel (`rekernel_enable`)**: поддержка Re:Kernel для управления заморозкой процессов.
- **Droidspaces (`droidspaces_enable`)**: конфиг и фиксы для контейнеров LXC / Docker.
- **KPM (`kpm_enable`)**: включение поддержки Kernel Patch Module (`CONFIG_KALLSYMS_ALL`). Статус включения/выключения отображается в логах сборки, в имени архива (`-kpm`) и в описании GitHub Release.
- **fgetpriority (`fgetpriority_enable`)**: скрытие системного вызова `getpriority` для защиты от обнаружения процессов приложениями.
- **VPNHide Next (`vpnhide_enable`)**: сокрытие статуса VPN-подключения от приложений.
- **RTL8812AU (`rtl8812au_enable`)**: встроенный в ядро драйвер USB Wi-Fi Realtek 88XXau (поддерживает TP-Link Archer T4UH v2 `2357:010E`, Monitor Mode и Packet Injection).
- **Disable LTO / CFI (`disable_lto_cfi`)**: отключение LTO и CFI для более быстрой сборки или отладки.

---

### Как запустить сборку

1. Перейдите во вкладку **Actions** вашего репозитория.
2. Выберите нужный workflow на русском (`... (RU)`) или английском (`... (EN)`).
3. Нажмите **Run workflow**, выберите ветку ядра, форк KernelSU и отметьте нужные модули.
4. После завершения:
   - если галочка **«Выложить в Releases?»** включена, архивы `AnyKernel3` автоматически публикуются в новом релизе во вкладке **Releases**;
   - если выключена, готовые архивы сохраняются в **Artifacts** данного запуска для тестирования.

---

### Благодарности

- Оригинальный проект: [JackA1ltman/NonGKI_Kernel_Build_2nd](https://github.com/JackA1ltman/NonGKI_Kernel_Build_2nd)
- Контрибьюторы серии [Version 1.x](https://github.com/JackA1ltman/NonGKI_Kernel_Build): [@adontoo](https://github.com/adontoo), [@PeterTea5822](https://github.com/PeterTea5822), [@pkczc](https://github.com/pkczc), [@yu13140](https://github.com/yu13140)
- [KernelSU_Action](https://github.com/xiaoleGun/KernelSU_Action) - @xiaoleGun

### Авторские права и используемые проекты

- [KernelSU](https://github.com/tiann/KernelSU) - @tiann
  - [rsuntk](https://github.com/rsuntk/KernelSU) - @rsuntk ([rsuntk-SUSFS](https://github.com/cyberc3dr/KernelSU) - @cyberc3dr)
  - [xxKSU](https://github.com/RexxSU/KernelSU) - @RexxSU
  - [SukiSU-Nova](https://github.com/SukiSU-Nova/SukiSU-Nova) - @ShirkNeko
    - [BakaSU](https://github.com/Baka-SU/BakaSU) - @BakaSU Development ([ReSukiSU_CI](https://github.com/cctv18/ReSukiSU_CI) - @cctv18)
  - [KernelSU-Next](https://github.com/KernelSU-Next/KernelSU-Next) - @rifsxd
- [SUSFS](https://gitlab.com/simonpunk/susfs4ksu) - @simonpunk
- [Re:Kernel](https://github.com/Sakion-Team/Re-Kernel) - @Sakion-Team
- [Baseband Guard](https://github.com/vc-teahouse/Baseband-guard) - @秋刀鱼
- [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS) - @ravindu644
- [NoMount](https://github.com/maxsteeel/nomount) - @maxsteeel
- [fgetpriority](https://github.com/aerath-stuff/fgetpriority) - @aerath-stuff
- [VPNHide Next](https://github.com/soranerai/vpnhide_next) - @soranerai
- [RTL8812AU](https://github.com/aircrack-ng/rtl8812au) - @aircrack-ng
- [AnyKernel3](https://github.com/osm0sis/AnyKernel3) - @osm0sis
- Авторы ядер: [LineageOS](https://github.com/LineageOS/android_kernel_xiaomi_sm8250), [@kvsnr113](https://github.com/kvsnr113/xiaomi_sm8250_kernel_e404), [@rezadinosaurus](https://github.com/rezadinosaurus/android_kernel_qcom_sm8250)

