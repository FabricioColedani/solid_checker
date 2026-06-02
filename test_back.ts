// test_backend.ts

// 1. VIOLACIÓN DE SRP (Más de 10 métodos simulados)
class AccountManager {
    create() {}
    read() {}
    update() {}
    delete() {}
    login() {}
    logout() {}
    sendToken() {}
    logAction() {}
    connectDB() {}
    verifyPayment() {}
    generateInvoice() {} // Método 11: Disparará la alerta SRP
}

// 2. VIOLACIÓN DE OCP (Exceso de condicionales)
function processNotification(type: string) {
    if (type === "email") {
        // ...
    } else if (type === "sms") {
        // ...
    } else if (type === "push") {
        // ...
    } else if (type === "slack") {
        // ...
    } else if (type === "discord") {
        // ...
    }
}

// 3. VIOLACIÓN DE LSP (Lanzar error de no implementado en herencia)
class ReadOnlyConfig {
    saveSettings() {
        throw new Error("Method not implemented. ReadOnlyConfig cannot save.");
    }
}