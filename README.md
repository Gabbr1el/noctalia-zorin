 # Instalador do Noctalia 5 para Zorin OS 18                                                                                                                                                 
                                                      
  Script Python para compilar e instalar o **Noctalia 5** no **Zorin OS 18**, baseado no Ubuntu 24.04 Noble.                                                                                  
                                                                                                                                                                                              
  O Zorin OS 18 não possui todas as versões exigidas pelo Noctalia 5 em seus repositórios. Este instalador compila as dependências incompatíveis separadamente em `/opt`, sem substituir as   
  bibliotecas do sistema.                             

  ## O que o script instala

  O script:

  1. Instala as dependências disponíveis pelo APT.
  2. Seleciona GCC 15 ou Clang 19/20.
  3. Verifica o suporte ao header C++23 `<flat_set>`.
  4. Compila e instala `sdbus-c++ 2.1.0` em:
     ```text
     /opt/sdbus-cpp-2
  5. Compila e instala Wayland 1.23.1 em:
  /opt/wayland-noctalia
  6. Usa o WirePlumber 0.5 previamente instalado em:
  /opt/wireplumber-0.5
  7. Compila o Noctalia em:
  ~/noctalia/build-zorin
  8. Instala o Noctalia para o usuário atual em:
  ~/.local
  9. Cria um launcher que carrega as bibliotecas corretas:
  ~/.local/bin/noctalia-zorin

  Requisitos

  - Zorin OS 18 baseado no Ubuntu Noble
  - Arquitetura amd64
  - Python 3
  - Acesso à internet
  - Permissão para usar sudo
  - GCC 15, Clang 19 ou Clang 20
  - WirePlumber 0.5 instalado em /opt/wireplumber-0.5

  Estrutura esperada

  Coloque os arquivos no mesmo diretório:

  noctalia-installer/
  ├── README.md
  └── install_noctalia.py

  Como executar

  Dê permissão de execução ao script:

  chmod +x install_noctalia.py

  Execute como usuário normal:

  ./install_noctalia.py

  Também é possível executá-lo diretamente com Python:

  python3 install_noctalia.py

  ▎ Não execute o script inteiro com sudo. Ele solicitará a senha quando precisar instalar pacotes ou arquivos em /opt.

  Executando o Noctalia

  Após a instalação:

  ~/.local/bin/noctalia-zorin

  Opcionalmente, verifique se ~/.local/bin está no seu PATH:

  echo "$PATH"

  Se estiver, execute simplesmente:

  noctalia-zorin

  Por que existe um launcher separado?

  O Noctalia precisa carregar versões mais recentes de algumas bibliotecas:

  - sdbus-c++ 2.x
  - Wayland 1.23.1
  - WirePlumber 0.5

  Essas bibliotecas ficam isoladas em /opt. O launcher configura LD_LIBRARY_PATH apenas para o processo do Noctalia, evitando alterar o comportamento do desktop ou de outros programas.

  Não adicione globalmente essas bibliotecas ao arquivo /etc/ld.so.conf e não substitua as versões fornecidas pelo Zorin OS.

  Diretórios utilizados

  Código-fonte

  ~/sdbus-cpp
  ~/wayland-noctalia-source
  ~/noctalia

  Dependências isoladas

  /opt/sdbus-cpp-2
  /opt/wayland-noctalia
  /opt/wireplumber-0.5

  Instalação do Noctalia

  ~/.local/bin/noctalia
  ~/.local/bin/noctalia-zorin
  ~/.local/share/noctalia

  Atualização

  Execute novamente:

  python3 install_noctalia.py

  O script tenta atualizar os repositórios existentes sem sobrescrever alterações locais.

  Se ~/noctalia possuir modificações locais, elas serão preservadas e a atualização automática desse repositório será ignorada.

  Solução de problemas

  fatal error: flat_set: Arquivo ou diretório inexistente

  O compilador selecionado não possui suporte suficiente ao C++23.

  Verifique o GCC 15:

  g++-15 --version
  printf '#include <flat_set>\nint main(){}\n' |
    g++-15 -std=c++23 -x c++ - -fsyntax-only

  O script seleciona automaticamente, nesta ordem:

  1. GCC 15
  2. Clang 20
  3. Clang 19

  ServiceName in namespace sdbus does not name a type

  O build encontrou sdbus-c++ 1.x em vez da versão isolada 2.x.

  Verifique:

  PKG_CONFIG_PATH="/opt/sdbus-cpp-2/lib/x86_64-linux-gnu/pkgconfig:/opt/sdbus-cpp-2/lib/pkgconfig" \
  pkg-config --modversion sdbus-c++

  A versão precisa ser 2.x ou superior.

  wl_proxy_get_display was not declared

  O build encontrou o Wayland 1.22 do sistema em vez do Wayland isolado.

  Verifique:

  PKG_CONFIG_PATH="/opt/wayland-noctalia/lib/x86_64-linux-gnu/pkgconfig:/opt/wayland-noctalia/lib/pkgconfig" \
  pkg-config --modversion wayland-client

  A versão precisa ser 1.23.1 ou superior.

  WirePlumber 0.5 não encontrado

  Verifique:

  find /opt/wireplumber-0.5 \
    -name 'wireplumber-0.5.pc' \
    -print

  O resultado esperado é semelhante a:

  /opt/wireplumber-0.5/lib/x86_64-linux-gnu/pkgconfig/wireplumber-0.5.pc

  Falha por cache antigo do Meson

  O script executa meson setup --wipe quando encontra um build anterior. Para fazer isso manualmente:

  cd ~/noctalia
  meson setup build-zorin --wipe \
    --prefix="$HOME/.local" \
    --buildtype=release \
    -Db_lto=true

  As variáveis PKG_CONFIG_PATH, LD_LIBRARY_PATH, CC e CXX também precisam estar configuradas ao executar esse comando manualmente.

  Remoção

  Remover o Noctalia

  Se o diretório de build ainda existir:

  meson uninstall -C ~/noctalia/build-zorin

  Remova o launcher, se necessário:

  rm -f ~/.local/bin/noctalia-zorin

  Remover as dependências isoladas

  Os comandos abaixo removem diretórios de /opt e precisam ser revisados cuidadosamente antes da execução:

  sudo rm -rf /opt/sdbus-cpp-2
  sudo rm -rf /opt/wayland-noctalia
  sudo rm -rf /opt/wireplumber-0.5

  Não remova /opt/wireplumber-0.5 se outro programa depender dele.

  Remover os códigos-fonte e builds

  Opcionalmente:

  rm -rf ~/sdbus-cpp
  rm -rf ~/wayland-noctalia-source
  rm -rf ~/noctalia

  Esses comandos apagam permanentemente os diretórios, incluindo possíveis alterações locais.

  Observações importantes

  - Não adicione o repositório do Ubuntu 26.04 ao Zorin OS 18.
  - Não substitua o Wayland fornecido pelo sistema.
  - Não substitua o WirePlumber usado pela sessão de áudio.
  - Não execute /opt/wireplumber-0.5/bin/wireplumber como serviço.
  - Use noctalia-zorin para garantir que as bibliotecas isoladas sejam carregadas.
  - A instalação manual não possui integração automática com atualizações do APT.

  Licença

  Este README documenta apenas o script de instalação. O Noctalia e suas dependências mantêm suas respectivas licenças.
