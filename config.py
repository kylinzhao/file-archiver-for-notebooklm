"""
文件格式标准化配置
定义标准格式白名单和转换规则
"""

# 标准格式白名单 - 这些格式的文件直接复制
STANDARD_FORMATS = {
    # 文档类
    'pdf', 'txt', 'md', 'docx', 'csv', 'epub',

    # 图片类
    'avif', 'bmp', 'gif', 'ico', 'jp2', 'png', 'webp',
    'tif', 'tiff', 'heic', 'heif', 'jpeg', 'jpg', 'jpe',

    # 音频类
    '3g2', '3gp', 'aac', 'aif', 'aifc', 'aiff', 'amr',
    'au', 'cda', 'm4a', 'mid', 'mp3', 'ogg', 'opus',
    'ra', 'ram', 'snd', 'wav', 'wma',

    # 视频类
    'avi', 'mp4', 'mpeg', 'mpg', 'mov', 'mkv', 'flv', 'wmv'
}

# 需要转换的格式及其转换规则
CONVERSION_RULES = {
    'xlsx': {
        'target_format': 'csv',
        'converter': 'excel_converter',
        'description': 'Excel转CSV（多sheet处理，内容去重）'
    },
    'pptx': {
        'target_format': 'pdf',
        'converter': 'ppt_converter',
        'description': 'PowerPoint转PDF'
    },
    'xmind': {
        'target_format': 'md',
        'converter': 'xmind_converter',
        'description': 'XMind思维导图转Markdown'
    }
}

# 需要跳过的文件类型（不处理也不转移）
SKIP_FORMATS = {
    'py', 'js', 'ts', 'jsx', 'tsx', 'java', 'c', 'cpp', 'h', 'hpp',
    'cs', 'go', 'rs', 'php', 'rb', 'swift', 'kt', 'scala', 'r',
    'sh', 'bash', 'zsh', 'fish', 'ps1', 'bat', 'cmd',
    'json', 'xml', 'yaml', 'yml', 'toml', 'ini', 'cfg', 'conf',
    'zip', 'tar', 'gz', 'bz2', '7z', 'rar', 'iso',
    'dll', 'so', 'dylib', 'exe', 'app', 'bin',
    'class', 'jar', 'war', 'ear',
    'o', 'a', 'lib', 'obj',
    'sqlite', 'db', 'mdb'
}

# 系统文件（需要删除）
SYSTEM_FILES = {
    '.DS_Store', 'Thumbs.db', 'desktop.ini', '.git', '.gitignore',
    '.svn', '.hg', '.idea', '.vscode', 'node_modules'
}

# 去重文件的后缀标记
DEDUP_SUFFIX = '_dedup'

# 默认输出目录后缀
DEFAULT_OUTPUT_SUFFIX = '-标准化'

# 报告文件名前缀
REPORT_PREFIX = '转换报告'
