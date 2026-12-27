import os


def client_dir(cwd):
    """
    Return the client folder being patched.

    The standalone patcher sets IMVY_CLIENT_DIR to the target folder.
    Older build flows keep the client in <cwd>/IMVUClient.
    """
    return os.environ.get('IMVY_CLIENT_DIR') or os.path.join(cwd, 'IMVUClient')
