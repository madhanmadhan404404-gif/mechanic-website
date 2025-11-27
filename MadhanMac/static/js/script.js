document.addEventListener('DOMContentLoaded', function() {
    const checkboxes = document.querySelectorAll('input[name="services"]');
    const totalDisplay = document.getElementById('total-cost');
    const hiddenTotalInput = document.getElementById('hidden_total_cost');

    function calculateTotal() {
        let total = 0;
        checkboxes.forEach(checkbox => {
            if (checkbox.checked) {
                total += parseInt(checkbox.getAttribute('data-price'));
            }
        });
        
        totalDisplay.textContent = '₹' + total;
        if (hiddenTotalInput) {
            hiddenTotalInput.value = total;
        }
    }

    checkboxes.forEach(checkbox => {
        checkbox.addEventListener('change', calculateTotal);
    });
});
