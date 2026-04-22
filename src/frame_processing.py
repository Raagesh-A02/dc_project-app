import cv2

def to_grayscale(frame):
    """Convert frame to grayscale."""
    return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

def resize_frame(frame, scale=0.5):
    """Resize frame by given scale factor."""
    h, w = frame.shape[:2]
    return cv2.resize(frame, (int(w*scale), int(h*scale)), interpolation=cv2.INTER_AREA)

def frame_difference(current, previous):
    """Compute difference between two frames."""
    if previous is None:
        return current
    diff = (current.astype("int16") - previous.astype("int16")) % 256
    return diff.astype("uint8")
