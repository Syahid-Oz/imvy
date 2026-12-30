from abc import ABCMeta

from collections import namedtuple
from .. import Context

Replacement = namedtuple("Replacement", ['name', 'pattern', 'path'])


class Patch(object):
    __metaclass__ = ABCMeta
    """
    Base class for patches, a collection of replacements to apply to a file or files.
    """

    def __init__(self):
        self.replacements = []  # type: list

    def register(self, name, filename, pattern):
        """
        Register a replacement to apply to a file.
        :param str name:
        :param str filename:
        :param str pattern:
        :return:
        """
        self.replacements.append(Replacement(name, pattern, filename))

    def setup(self, context):
        """
        Called to set up the patch, this is called before the patch is applied.
        :param Context.Context context:
        :return:
        """
        pass

    def apply(self, context):
        """
        :param Context context:
        :return:
        """
        self.patch(context)

    def patch(self, context):
        """
        :param Context context:
        :return:
        """
        pass

    def cleanup(self, context):
        """
        :param Context context:
        :return:
        """
        pass
