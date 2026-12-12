from collections import defaultdict


class Registry(type):
    """Meta class to register classes combining with their bases.

    For class to be registered, it must have unique string name set on
    `_name` attribute. Classes with _inherit attribute that match _name
    attribute, will be used as bases.
    """

    registry = {}
    _subclasses = defaultdict(set)

    def __new__(cls, *args, **kwargs):
        """Register new class."""
        instance = super().__new__(cls, *args, **kwargs)
        _name = instance._name
        if not _name and not instance._inherit:
            return instance
        inherit_list = cls._get_inherit_list(instance._inherit)
        if _name and any(i == _name for i in inherit_list):
            raise ValueError(f"_name and _inherit must be different. Got '{_name}'!")
        if _name:
            if inherit_list:
                cls._extend_class(instance, inherit_list)
            else:
                cls.registry[_name] = instance
        else:
            cls._include_classes(inherit_list, [instance])
            cls._update_subclasses(inherit_list)
        return instance

    @classmethod
    def _get_inherit_list(cls, _inherit):
        if _inherit:
            if isinstance(_inherit, str):
                return [_inherit]
            return _inherit
        return []

    @classmethod
    def _setup_class(cls, old_class, childs=None, parents=None):
        if not childs and not parents:
            raise ValueError("To set up class, childs and or parents must be supplied!")
        bases = []
        _name = old_class._name
        if childs:
            bases.extend(childs)
        bases.append(old_class)
        if parents:
            bases.extend(parents)
        return type(
            # We must not keep _inherit attribute, otherwise we will
            # trigger infinite loop where class tries to inherit itself.
            _name,
            tuple(bases),
            {"_name": _name, "_inherit": None},
        )

    @classmethod
    def _extend_class(cls, instance, inherit_list):
        """Create new class subclassing parents.

        E.g.

        class Include(Base):
            _name = 'my.new.class'
            _inherit = 'my.parent'

        """
        parents = [cls.registry[_inherit] for _inherit in inherit_list]
        _name = instance._name
        cls.registry[_name] = cls._setup_class(instance, parents=parents)
        for _inherit in inherit_list:
            cls._subclasses[_inherit].add(_name)

    @classmethod
    def _include_classes(cls, inherit_list, childs):
        """Update existing classes adding childs behavior.

        E.g.

        class Include(Base):
            _inherit = 'my.class'

        """
        for _inherit in inherit_list:
            old_class = cls.registry[_inherit]
            cls.registry[_inherit] = cls._setup_class(old_class, childs=childs)

    @classmethod
    def _update_subclasses(cls, inherit_list):
        for _inherit in inherit_list:
            subclass_names = cls._subclasses[_inherit]
            parent_class = cls.registry[_inherit]
            for subclass_name in subclass_names:
                # This triggers __new__ call with only _name set,
                # so registry will be updated via recursion.
                cls._setup_class(cls.registry[subclass_name], parents=[parent_class])


class Base(metaclass=Registry):
    """Base class to subclass for inheritance.

    Inheritance and new class creation happens using _name and _inherit
    attributes.

    Attributes:
        _name (str): defines name for class. Used as key in classes
            registry.
        _inherit (str or list): defines inherited classes.

    Possible scenarios:
        1. Using _name only. Will create new inheriting only Base
            functionality. Can be used as a parent for other classes.
        2. Using _inherit only. Will update inherited class, which will
            update its subclasses (if there is any). No new class is
            registered here.
        3. Using _name and _inherit together. Will create new class and
            inherits all behavior from specified classes on _inherit.
            _name and _inherit can't have same name!

        If _inherit is a string, it means inherit single class, if list,
        can inherit more than one.

    """

    _name = None
    _inherit = None
