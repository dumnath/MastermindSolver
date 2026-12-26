def refresh(widget):
    widget.style().unpolish(widget)
    widget.style().polish(widget)
    widget.update()

def set_property(widget, name, value):
    widget.setProperty(name, value)
    refresh(widget)