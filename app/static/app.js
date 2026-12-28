(function () {
    "use strict";
    var body = document.getElementById("chatBody");
    if (body) {
        var forms = body.querySelectorAll("form");
        if (forms.length) { forms[forms.length - 1].scrollIntoView({ block: "nearest" }); }
    }
    // "Tidak ada satu pun" tidak boleh dicentang bersama tanda bahaya lain
    var checks = Array.prototype.slice.call(document.querySelectorAll('input[name="bahaya"]'));
    function validate() {
        if (!checks.length) { return; }
        var any = checks.some(function (c) { return c.checked; });
        checks[0].setCustomValidity(any ? "" : "Pilih minimal satu, atau 'Tidak ada satu pun'.");
    }
    checks.forEach(function (box) {
        box.addEventListener("change", function () {
            if (box.checked) {
                checks.forEach(function (other) {
                    if (other !== box && (box.hasAttribute("data-exclusive") || other.hasAttribute("data-exclusive"))) {
                        other.checked = false;
                    }
                });
            }
            validate();
        });
    });
    validate();
    // cegah kirim ganda
    document.querySelectorAll("form").forEach(function (form) {
        form.addEventListener("submit", function () {
            window.setTimeout(function () {
                form.querySelectorAll("button").forEach(function (b) { b.disabled = true; });
            }, 0);
        });
    });
    window.addEventListener("pageshow", function () {
        document.querySelectorAll("button").forEach(function (b) { b.disabled = false; });
    });
})();
