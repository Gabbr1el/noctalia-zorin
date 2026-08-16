#!/usr/bin/env python3                                                                                                                                                                      
                                                    
import os
import shutil
import subprocess
import sys
from pathlib import Path


HOME = Path.home()

SDBUS_SOURCE = HOME / "sdbus-cpp"
SDBUS_PREFIX = Path("/opt/sdbus-cpp-2")

WAYLAND_SOURCE = HOME / "wayland-noctalia-source"
WAYLAND_PREFIX = Path("/opt/wayland-noctalia")

WIREPLUMBER_PREFIX = Path("/opt/wireplumber-0.5")

NOCTALIA_SOURCE = HOME / "noctalia"
NOCTALIA_PREFIX = HOME / ".local"
NOCTALIA_BUILD = NOCTALIA_SOURCE / "build-zorin"


def run(command, *, cwd=None, env=None, sudo=False):
    cmd = [str(item) for item in command]

    if sudo:
        cmd.insert(0, "sudo")

    print(f"\n+ {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=cwd, env=env, check=True)


def command_output(command, *, cwd=None, env=None):
    result = subprocess.run(
        [str(item) for item in command],
        cwd=cwd,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def clone_or_update(url, destination, ref):
    if (destination / ".git").is_dir():
        print(f"\nRepositório já existente: {destination}")

        status = command_output(
            ["git", "status", "--porcelain"],
            cwd=destination,
        )

        run(["git", "fetch", "--tags", "origin"], cwd=destination)

        if status:
            print(
                "Aviso: existem alterações locais. "
                "Elas não serão sobrescritas."
            )
            return

        run(["git", "checkout", ref], cwd=destination)

        branch = command_output(
            ["git", "symbolic-ref", "--quiet", "--short", "HEAD"],
            cwd=destination,
        ) if is_on_branch(destination) else ""

        if branch:
            run(["git", "pull", "--ff-only"], cwd=destination)

        return

    if destination.exists():
        if not destination.is_dir():
            raise RuntimeError(
                f"{destination} existe e não é um diretório."
            )

        if any(destination.iterdir()):
            raise RuntimeError(
                f"{destination} existe, não está vazio e não é "
                "um repositório Git."
            )

    run(
        [
            "git",
            "clone",
            "--branch",
            ref,
            "--depth",
            "1",
            url,
            destination,
        ]
    )


def is_on_branch(repository):
    result = subprocess.run(
        ["git", "symbolic-ref", "--quiet", "HEAD"],
        cwd=repository,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return result.returncode == 0


def find_pkgconfig_directory(prefix, patterns):
    for pattern in patterns:
        matches = sorted(prefix.rglob(pattern))
        if matches:
            return matches[0].parent

    raise RuntimeError(
        f"Não encontrei os arquivos pkg-config esperados em {prefix}."
    )


def find_library_directories(prefix):
    candidates = [
        prefix / "lib" / "x86_64-linux-gnu",
        prefix / "lib64",
        prefix / "lib",
    ]

    return [path for path in candidates if path.is_dir()]


def pkg_version(package, env):
    return command_output(
        ["pkg-config", "--modversion", package],
        env=env,
    )


def parse_version(version):
    components = []

    for part in version.split("."):
        digits = ""

        for character in part:
            if character.isdigit():
                digits += character
            else:
                break

        if not digits:
            break

        components.append(int(digits))

    return tuple(components)


def select_compiler():
    candidates = [
        ("gcc-15", "g++-15"),
        ("clang-20", "clang++-20"),
        ("clang-19", "clang++-19"),
    ]

    for cc, cxx in candidates:
        if shutil.which(cc) and shutil.which(cxx):
            print(f"\nCompiladores selecionados: {cc} e {cxx}")
            return cc, cxx

    raise RuntimeError(
        "Não foi encontrado um compilador compatível com "
        "std::flat_set. Instale GCC 15 ou Clang 19."
    )


def verify_flat_set(cxx):
    source = """
#include <flat_set>

int main()
{
    std::flat_set<int> values{1, 2, 3};
    return values.contains(2) ? 0 : 1;
}
"""

    print(f"\nVerificando suporte a <flat_set> em {cxx}...")

    result = subprocess.run(
        [cxx, "-std=c++23", "-x", "c++", "-", "-fsyntax-only"],
        input=source,
        text=True,
        capture_output=True,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"{cxx} não oferece suporte funcional a <flat_set>.\n"
            f"{result.stderr.strip()}"
        )


def confirm_supported_system():
    os_release_path = Path("/etc/os-release")

    if not os_release_path.exists():
        raise RuntimeError(
            "Não foi possível identificar a distribuição."
        )

    os_release = os_release_path.read_text(encoding="utf-8")

    if "UBUNTU_CODENAME=noble" in os_release:
        return

    print(
        "\nAviso: este script foi preparado para Zorin OS 18, "
        "baseado no Ubuntu Noble."
    )

    answer = input("Deseja continuar mesmo assim? [s/N] ")

    if answer.strip().lower() not in {"s", "sim", "y", "yes"}:
        print("Operação cancelada.")
        sys.exit(0)


def install_system_dependencies():
    packages = [
        "build-essential",
        "cmake",
        "meson",
        "ninja-build",
        "pkg-config",
        "g++",
        "git",
        "just",
        "libexpat1-dev",
        "libffi-dev",
        "libxml2-dev",
        "libsystemd-dev",
        "libwayland-dev",
        "wayland-protocols",
        "libegl-dev",
        "libgles-dev",
        "libfreetype-dev",
        "libfontconfig-dev",
        "libcairo2-dev",
        "libpango1.0-dev",
        "libharfbuzz-dev",
        "libxkbcommon-dev",
        "libglib2.0-dev",
        "libsecret-1-dev",
        "libsodium-dev",
        "libpipewire-0.3-dev",
        "libpam0g-dev",
        "libpolkit-agent-1-dev",
        "libpolkit-gobject-1-dev",
        "libcurl4-openssl-dev",
        "libwebp-dev",
        "libjxl-dev",
        "libsndfile1-dev",
        "librsvg2-dev",
        "libqalculate-dev",
        "libmd4c-dev",
        "libtomlplusplus-dev",
        "nlohmann-json3-dev",
        "libstb-dev",
        "libjemalloc-dev",
        "libical-dev",
    ]

    print("\nInstalando dependências do sistema...")
    run(["apt", "update"], sudo=True)
    run(["apt", "install", "-y", *packages], sudo=True)


def build_sdbus():
    print("\nPreparando sdbus-c++ 2.x...")

    clone_or_update(
        "https://github.com/Kistler-Group/sdbus-cpp.git",
        SDBUS_SOURCE,
        "v2.1.0",
    )

    build_directory = SDBUS_SOURCE / "build-noctalia"

    run(
        [
            "cmake",
            "-S",
            ".",
            "-B",
            build_directory,
            "-DCMAKE_BUILD_TYPE=Release",
            f"-DCMAKE_INSTALL_PREFIX={SDBUS_PREFIX}",
            "-DSDBUSCPP_BUILD_CODEGEN=OFF",
            "-DSDBUSCPP_BUILD_EXAMPLES=OFF",
            "-DSDBUSCPP_BUILD_TESTS=OFF",
        ],
        cwd=SDBUS_SOURCE,
    )

    run(
        [
            "cmake",
            "--build",
            build_directory,
            "--parallel",
        ],
        cwd=SDBUS_SOURCE,
    )

    run(
        [
            "cmake",
            "--install",
            build_directory,
        ],
        cwd=SDBUS_SOURCE,
        sudo=True,
    )


def build_wayland():
    print("\nPreparando Wayland 1.23.1...")

    clone_or_update(
        "https://gitlab.freedesktop.org/wayland/wayland.git",
        WAYLAND_SOURCE,
        "1.23.1",
    )

    build_directory = WAYLAND_SOURCE / "build-noctalia"

    setup_command = [
        "meson",
        "setup",
        build_directory,
        f"--prefix={WAYLAND_PREFIX}",
        "--buildtype=release",
        "-Ddocumentation=false",
        "-Ddtd_validation=false",
        "-Dtests=false",
    ]

    if (build_directory / "meson-private" / "coredata.dat").exists():
        setup_command.append("--reconfigure")

    run(
        setup_command,
        cwd=WAYLAND_SOURCE,
    )

    run(
        [
            "meson",
            "compile",
            "-C",
            build_directory,
        ],
        cwd=WAYLAND_SOURCE,
    )

    run(
        [
            "meson",
            "install",
            "-C",
            build_directory,
        ],
        cwd=WAYLAND_SOURCE,
        sudo=True,
    )


def create_build_environment(cc, cxx):
    sdbus_pkgconfig = find_pkgconfig_directory(
        SDBUS_PREFIX,
        ["sdbus-c++.pc", "sdbus-c++*.pc"],
    )

    wayland_pkgconfig = find_pkgconfig_directory(
        WAYLAND_PREFIX,
        ["wayland-client.pc"],
    )

    wireplumber_pkgconfig = find_pkgconfig_directory(
        WIREPLUMBER_PREFIX,
        ["wireplumber-0.5.pc"],
    )

    env = os.environ.copy()
    env["CC"] = cc
    env["CXX"] = cxx

    pkgconfig_paths = [
        wayland_pkgconfig,
        sdbus_pkgconfig,
        wireplumber_pkgconfig,
    ]

    old_pkg_config_path = env.get("PKG_CONFIG_PATH")

    if old_pkg_config_path:
        pkgconfig_paths.extend(
            Path(path)
            for path in old_pkg_config_path.split(":")
            if path
        )

    env["PKG_CONFIG_PATH"] = ":".join(
        str(path) for path in pkgconfig_paths
    )

    library_paths = [
        *find_library_directories(WAYLAND_PREFIX),
        *find_library_directories(SDBUS_PREFIX),
        *find_library_directories(WIREPLUMBER_PREFIX),
    ]

    old_library_path = env.get("LD_LIBRARY_PATH")

    if old_library_path:
        library_paths.extend(
            Path(path)
            for path in old_library_path.split(":")
            if path
        )

    env["LD_LIBRARY_PATH"] = ":".join(
        str(path) for path in library_paths
    )

    return env


def verify_dependencies(env):
    sdbus_version = pkg_version("sdbus-c++", env)
    wayland_version = pkg_version("wayland-client", env)
    wireplumber_version = pkg_version("wireplumber-0.5", env)

    print(f"\nsdbus-c++ detectado: {sdbus_version}")
    print(f"Wayland detectado: {wayland_version}")
    print(f"WirePlumber detectado: {wireplumber_version}")

    if parse_version(sdbus_version) < (2, 0, 0):
        raise RuntimeError(
            "O Noctalia requer sdbus-c++ 2.x ou mais recente, "
            f"mas foi encontrada a versão {sdbus_version}."
        )

    if parse_version(wayland_version) < (1, 23, 0):
        raise RuntimeError(
            "O Noctalia requer uma versão recente do Wayland, "
            f"mas foi encontrada a versão {wayland_version}."
        )

    if parse_version(wireplumber_version) < (0, 5, 0):
        raise RuntimeError(
            "O Noctalia requer WirePlumber 0.5.x, "
            f"mas foi encontrada a versão {wireplumber_version}."
        )


def build_noctalia(env):
    print("\nPreparando o código do Noctalia...")

    clone_or_update(
        "https://github.com/noctalia-dev/noctalia",
        NOCTALIA_SOURCE,
        "main",
    )

    setup_command = [
        "meson",
        "setup",
        NOCTALIA_BUILD,
        f"--prefix={NOCTALIA_PREFIX}",
        "--buildtype=release",
        "-Db_lto=true",
    ]

    if (NOCTALIA_BUILD / "meson-private" / "coredata.dat").exists():
        setup_command.append("--wipe")

    print("\nConfigurando Noctalia...")
    run(
        setup_command,
        cwd=NOCTALIA_SOURCE,
        env=env,
    )

    print("\nCompilando Noctalia...")
    run(
        [
            "meson",
            "compile",
            "-C",
            NOCTALIA_BUILD,
        ],
        cwd=NOCTALIA_SOURCE,
        env=env,
    )

    print("\nInstalando Noctalia no diretório do usuário...")
    run(
        [
            "meson",
            "install",
            "-C",
            NOCTALIA_BUILD,
        ],
        cwd=NOCTALIA_SOURCE,
        env=env,
    )


def create_launcher():
    launcher = NOCTALIA_PREFIX / "bin" / "noctalia-zorin"
    launcher.parent.mkdir(parents=True, exist_ok=True)

    library_paths = [
        *find_library_directories(WAYLAND_PREFIX),
        *find_library_directories(SDBUS_PREFIX),
        *find_library_directories(WIREPLUMBER_PREFIX),
    ]

    joined_paths = ":".join(str(path) for path in library_paths)

    launcher.write_text(
        "#!/bin/sh\n"
        f'export LD_LIBRARY_PATH="{joined_paths}'
        '${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"\n'
        f'exec "{NOCTALIA_PREFIX}/bin/noctalia" "$@"\n',
        encoding="utf-8",
    )
    launcher.chmod(0o755)

    return launcher


def main():
    if os.geteuid() == 0:
        raise RuntimeError(
            "Não execute todo o script como root. Execute com:\n"
            "python3 install_noctalia.py"
        )

    confirm_supported_system()
    install_system_dependencies()

    wireplumber_pc = list(
        WIREPLUMBER_PREFIX.rglob("wireplumber-0.5.pc")
    )

    if not wireplumber_pc:
        raise RuntimeError(
            "WirePlumber 0.5 não foi encontrado em "
            f"{WIREPLUMBER_PREFIX}.\n"
            "Instale-o antes de executar este script."
        )

    cc, cxx = select_compiler()
    verify_flat_set(cxx)

    build_sdbus()
    build_wayland()

    env = create_build_environment(cc, cxx)
    verify_dependencies(env)
    build_noctalia(env)

    launcher = create_launcher()

    print("\nInstalação concluída.")
    print("\nExecute o Noctalia com:")
    print(f"\n  {launcher}\n")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        print(
            "\nErro: o comando terminou com código "
            f"{error.returncode}.",
            file=sys.stderr,
        )
        sys.exit(error.returncode)
    except KeyboardInterrupt:
        print(
            "\nOperação cancelada pelo usuário.",
            file=sys.stderr,
        )
        sys.exit(130)
    except (OSError, RuntimeError) as error:
        print(f"\nErro: {error}", file=sys.stderr)
        sys.exit(1)
