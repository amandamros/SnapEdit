# 📸 Ubuntu Print Editor

Um editor de capturas de tela feito em Python e PySide6, otimizado para o Ubuntu 26.04.

## ✨ Funcionalidades
- Captura de tela integrada ao GNOME Portal.
- Ferramentas de edição: Quadrado, Círculo e Texto.
- Sistema de Desfazer (Undo).

## 🚀 Como rodar
1. Instale as dependências do sistema: `sudo apt install libgirepository-2.0-dev`
2. Instale as bibliotecas: `pip install -r requirements.txt`
3. Execute: `QT_QPA_PLATFORM=xcb python print.py`

## 🖥️ Criando um Atalho no Sistema (Ubuntu/GNOME)

Para que o app apareça no seu menu de aplicativos e no Dock, você pode criar um arquivo de atalho `.desktop`.

1. Crie um arquivo chamado `snapedit.desktop` na pasta de aplicativos do usuário:
   ```bash
   gedit ~/.local/share/applications/snapedit.desktop

    Cole o conteúdo abaixo (ajustando os caminhos /home/USUARIO/... para o seu diretório real):
    Ini, TOML

    [Desktop Entry]
    Name=SnapEdit 
    Comment=Captura e Edição de Prints
    # O comando abaixo já inclui a correção para transparência no Wayland
    Exec=env QT_QPA_PLATFORM=xcb /home/USUARIO/SnapEdit/venv/bin/python /home/USUARIO/SnapEdit/print.py
    Icon=camera-photo
    Terminal=false
    Type=Application
    Categories=Utility;Graphics;
    StartupWMClass=snapedit

    Dê permissão de execução ao arquivo:
    Bash

    chmod +x ~/.local/share/applications/snapedit.desktop

Agora, basta buscar por "SnapEdit" no menu de aplicativos do Ubuntu!


---

### Por que colocar isso é importante?

1.  **O Comando `Exec` com `env`**: Como você viu, o comando `QT_QPA_PLATFORM=xcb` é essencial para o app funcionar sem bugs. Deixar isso no `Exec` garante que o atalho não tenha bugs ao iniciar.
2.  **StartupWMClass**: Colocar `StartupWMClass=snapedit` (o mesmo nome que você definiu no `setObjectName` dentro do código) é o que faz o Ubuntu "entender" que aquela janela pertence àquele ícone no dock, evitando que apareça um ícone genérico ou duplicado.
3.  **Profissionalismo**: Projetos que ensinam como integrar ao sistema operacional passam muito mais credibilidade no GitHub.

**Dica:** Se você quiser ser ainda mais detalhista, pode até sugerir que a pessoa baixe um ícone `.png` bonitinho e coloque na pasta do projeto, mudando a linha `Icon=` para o caminho dessa imagem!
