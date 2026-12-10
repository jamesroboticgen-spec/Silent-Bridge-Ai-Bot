import keras
import tensorflow as tf


class CompatDepthwiseConv2D(tf.keras.layers.DepthwiseConv2D):

  def __init__(self, **kwargs):
    kwargs.pop("groups", None)
    super().__init__(**kwargs)


model = tf.keras.models.load_model(
    "keras_model.h5",
    compile=False,
    custom_objects={"DepthwiseConv2D": CompatDepthwiseConv2D},
)

model.summary()
print("Input shape :", model.input_shape)
print("Output shape:", model.output_shape)