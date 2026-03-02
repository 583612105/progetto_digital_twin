/**
 * n8n Code Node: BoardGame Milano Stock Validation
 * 
 * Questo script confronta la quantità richiesta dal POS con lo stock corrente in Supabase.
 * Input richiesti dai nodi precedenti:
 * - 'Webhook': contiene { sku, quantity } nel body.
 * - 'Get_Stock_Supabase': nodo Supabase che ha cercato lo SKU nella tabella inventory.
 * 
 * Ritorna un oggetto con la nuova quantità calcolata o solleva un errore se lo stock è insufficiente.
 */

// 1. Recupero dati dall'input dei nodi precedenti
// Assicurati che i nomi dei nodi corrispondano a quelli nel tuo workflow
const webhookBody = $node["Webhook"].json.body;
const supabaseData = $node["Get_Stock_Supabase"].json;

const sku = webhookBody.sku;
const requestedQty = parseInt(webhookBody.quantity);
const currentStock = parseInt(supabaseData.stock_quantity);

// 2. Double Check Logico (Filosofia del Sacchi)
console.log(`Validazione Stock per SKU: ${sku}. Richiesto: ${requestedQty}, Disponibile: ${currentStock}`);

if (isNaN(currentStock)) {
    throw new Error(`SKU ${sku} non trovato nell'inventario.`);
}

if (currentStock >= requestedQty) {
    // Calcolo nuova disponibilità
    const newStock = currentStock - requestedQty;
    
    return {
        sku: sku,
        sale_status: "validated",
        previous_stock: currentStock,
        requested_qty: requestedQty,
        new_stock_value: newStock,
        can_update_supabase: true,
        message: "Stock disponibile. Procedere con l'aggiornamento."
    };
} else {
    // Segnalazione errore (blocca il workflow o può essere gestito con un Error Trigger)
    throw new Error(`ATTENZIONE: Stock insufficiente per ${sku}. Mancano ${requestedQty - currentStock} unità.`);
}
