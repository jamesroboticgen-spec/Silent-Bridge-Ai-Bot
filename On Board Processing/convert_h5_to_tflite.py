import os
import numpy as np
import tensorflow as tf


class CompatDepthwiseConv2D(tf.keras.layers.DepthwiseConv2D):

  def __init__(self, **kwargs):
    kwargs.pop("groups", None)
    super().__init__(**kwargs)


# 1. Load keras_model.h5 without compiling (avoids optimizer/loss errors during conversion)
model = tf.keras.models.load_model(
    "keras_model.h5",
    compile=False,
    custom_objects={"DepthwiseConv2D": CompatDepthwiseConv2D},
)

print("Loaded model. Input shape:", model.input_shape)

# 2. Representative dataset for INT8 quantization
# NOTE: Replace np.random.rand(...) with ~30-50 real preprocessed images
# from your sign language dataset (shape: 224x224x3) for best accuracy.
calib_images = np.random.rand(30, 224, 224, 3).astype(np.float32)


def representative_dataset():
  for img in calib_images:
    yield [np.expand_dims(img, axis=0)]


# 3. Convert to full INT8 TFLite
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
converter.representative_dataset = representative_dataset
converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
converter.inference_input_type = tf.int8
converter.inference_output_type = tf.int8

tflite_model = converter.convert()

# 4. Save .tflite file
out_name = "keras_model_int8.tflite"
with open(out_name, "wb") as f:
  f.write(tflite_model)

print("Success! Saved:", out_name)
print("Original .h5 size (MB):", round(os.path.getsize("keras_model.h5") / (1024 * 1024), 2))
print("Converted .tflite size (KB):", round(os.path.getsize(out_name) / 1024, 1))

# 5. Print input/output details and quantization parameters
interp = tf.lite.Interpreter(model_content=tflite_model)
interp.allocate_tensors()
in_det = interp.get_input_details()[0]
out_det = interp.get_output_details()[0]
print("TFLite Input :", in_det["shape"], in_det["dtype"], in_det["quantization"])
print("TFLite Output:", out_det["shape"], out_det["dtype"], out_det["quantization"])