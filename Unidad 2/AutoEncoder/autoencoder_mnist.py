import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from keras import layers, models
from keras.datasets import mnist
from keras.callbacks import EarlyStopping

# Ubicacion de los archivos.
ruta = Path('.')

# Configuracion del autoencoder.
DIM_LATENTE = 32   # tamano de la version comprimida de cada imagen
EPOCAS = 30
BATCH_SIZE = 256

# Carga las imagenes de MNIST (no se usan las etiquetas, el autoencoder aprende solo).
(x_train, _), (x_test, _) = mnist.load_data()

# Normaliza los pixeles de 0 a 1 y convierte cada imagen de 28x28 en un vector de 784.
x_train = x_train.astype("float32").reshape(-1, 784) / 255.0
x_test = x_test.astype("float32").reshape(-1, 784) / 255.0

print("Imagenes de entrenamiento:", x_train.shape)
print("Imagenes de prueba:", x_test.shape)

# Encoder: comprime la imagen de 784 valores a solo 32.
entrada = layers.Input(shape=(784,))
x = layers.Dense(128, activation='relu')(entrada)
x = layers.Dense(64, activation='relu')(x)
latente = layers.Dense(DIM_LATENTE, activation='relu')(x)

# Decoder: reconstruye la imagen original a partir de los 32 valores.
x = layers.Dense(64, activation='relu')(latente)
x = layers.Dense(128, activation='relu')(x)
# Sigmoid mantiene la salida entre 0 y 1, igual que los pixeles.
salida = layers.Dense(784, activation='sigmoid')(x)

# Autoencoder completo (imagen -> imagen) y encoder solo (imagen -> version comprimida).
autoencoder = models.Model(entrada, salida)
encoder = models.Model(entrada, latente)

# Configura el modelo, el error es la diferencia entre la imagen original y la reconstruida.
autoencoder.compile(optimizer='adam', loss='mse')

autoencoder.summary()

# Detiene el entrenamiento si deja de mejorar.
early_stopping = EarlyStopping(
    monitor='val_loss',
    patience=5,
    restore_best_weights=True
)

# Entrena el autoencoder: la entrada y la salida esperada son la misma imagen.
print("Entrenando el autoencoder.")

history = autoencoder.fit(
    x_train, x_train,
    epochs=EPOCAS,
    batch_size=BATCH_SIZE,
    shuffle=True,
    validation_data=(x_test, x_test),
    callbacks=[early_stopping]
)

# Evalua el modelo.
perdida = autoencoder.evaluate(x_test, x_test, verbose=0)

print("Entrenamiento finalizado.")
print(f"Error de reconstruccion (MSE): {perdida:.4f}")
print(f"Compresion: 784 valores -> {DIM_LATENTE} valores")

# Guarda los modelos.
autoencoder.save(ruta / 'autoencoder_mnist.keras')
encoder.save(ruta / 'encoder_mnist.keras')

# Reconstruye imagenes de prueba y obtiene su version comprimida.
reconstruidas = autoencoder.predict(x_test[:10], verbose=0)
comprimidas = encoder.predict(x_test[:10], verbose=0)
print("Version comprimida de la primera imagen:")
print(np.round(comprimidas[0], 2))

# Grafica de imagenes originales y reconstruidas.
plt.figure(figsize=(15, 4))

for i in range(10):
    # Fila de arriba: imagen original.
    plt.subplot(2, 10, i + 1)
    plt.imshow(x_test[i].reshape(28, 28), cmap='gray')
    plt.axis('off')
    if i == 0:
        plt.title('Original', loc='left')

    # Fila de abajo: imagen reconstruida por el autoencoder.
    plt.subplot(2, 10, i + 11)
    plt.imshow(reconstruidas[i].reshape(28, 28), cmap='gray')
    plt.axis('off')
    if i == 0:
        plt.title('Reconstruida', loc='left')

plt.tight_layout()
plt.savefig(ruta / 'reconstrucciones.png')
plt.show()

# Grafica de perdida.
plt.figure(figsize=(6, 4))
plt.plot(history.history['loss'], label='Entrenamiento')
plt.plot(history.history['val_loss'], label='Validacion')
plt.title('Perdida del modelo')
plt.xlabel('Epocas')
plt.ylabel('Loss (MSE)')
plt.legend()
plt.grid()

# Guarda y muestra la grafica.
plt.tight_layout()
plt.savefig(ruta / 'grafica_perdida.png')
plt.show()
