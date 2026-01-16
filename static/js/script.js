// Main JavaScript for Bakery Coordination System

document.addEventListener("DOMContentLoaded", function () {
  // Initialize tooltips
  initTooltips();

  // Initialize date pickers
  initDatePickers();

  // Initialize form validation
  initFormValidation();

  // Initialize shift countdown timers
  initShiftTimers();

  // Initialize responsive menu
  initResponsiveMenu();
});

// Tooltip initialization
function initTooltips() {
  const tooltips = document.querySelectorAll("[data-tooltip]");

  tooltips.forEach((element) => {
    element.addEventListener("mouseenter", function (e) {
      const tooltipText = this.getAttribute("data-tooltip");
      const tooltip = document.createElement("div");
      tooltip.className = "tooltip";
      tooltip.textContent = tooltipText;
      tooltip.style.position = "absolute";
      tooltip.style.backgroundColor = "var(--dark-color)";
      tooltip.style.color = "white";
      tooltip.style.padding = "5px 10px";
      tooltip.style.borderRadius = "4px";
      tooltip.style.fontSize = "0.9rem";
      tooltip.style.zIndex = "1000";

      const rect = this.getBoundingClientRect();
      tooltip.style.top = rect.top - 35 + "px";
      tooltip.style.left =
        rect.left + rect.width / 2 - tooltip.offsetWidth / 2 + "px";

      document.body.appendChild(tooltip);

      this._tooltip = tooltip;
    });

    element.addEventListener("mouseleave", function () {
      if (this._tooltip) {
        this._tooltip.remove();
        this._tooltip = null;
      }
    });
  });
}

// Date picker initialization
function initDatePickers() {
  const dateInputs = document.querySelectorAll('input[type="date"]');

  dateInputs.forEach((input) => {
    // Set minimum date to today if not already set
    if (!input.hasAttribute("min")) {
      const today = new Date().toISOString().split("T")[0];
      input.setAttribute("min", today);
    }

    // Add date picker icon
    const wrapper = document.createElement("div");
    wrapper.className = "date-input-wrapper";
    wrapper.style.position = "relative";

    input.parentNode.insertBefore(wrapper, input);
    wrapper.appendChild(input);

    const icon = document.createElement("i");
    icon.className = "fas fa-calendar-alt date-picker-icon";
    icon.style.position = "absolute";
    icon.style.right = "12px";
    icon.style.top = "50%";
    icon.style.transform = "translateY(-50%)";
    icon.style.color = "var(--gray-color)";
    icon.style.pointerEvents = "none";

    wrapper.appendChild(icon);
  });
}

// Form validation
function initFormValidation() {
  const forms = document.querySelectorAll("form[needs-validation]");

  forms.forEach((form) => {
    form.addEventListener("submit", function (e) {
      if (!this.checkValidity()) {
        e.preventDefault();
        e.stopPropagation();

        // Add validation styles to invalid fields
        const invalidFields = this.querySelectorAll(":invalid");
        invalidFields.forEach((field) => {
          field.classList.add("is-invalid");

          // Create or update error message
          let errorMsg = field.nextElementSibling;
          if (!errorMsg || !errorMsg.classList.contains("invalid-feedback")) {
            errorMsg = document.createElement("div");
            errorMsg.className = "invalid-feedback";
            field.parentNode.insertBefore(errorMsg, field.nextSibling);
          }

          if (field.validity.valueMissing) {
            errorMsg.textContent = "This field is required";
          } else if (field.validity.typeMismatch) {
            errorMsg.textContent = "Please enter a valid value";
          } else if (field.validity.tooShort) {
            errorMsg.textContent = `Minimum length is ${field.minLength} characters`;
          } else if (field.validity.tooLong) {
            errorMsg.textContent = `Maximum length is ${field.maxLength} characters`;
          } else if (field.validity.rangeUnderflow) {
            errorMsg.textContent = `Minimum value is ${field.min}`;
          } else if (field.validity.rangeOverflow) {
            errorMsg.textContent = `Maximum value is ${field.max}`;
          }
        });

        // Scroll to first invalid field
        const firstInvalid = this.querySelector(":invalid");
        if (firstInvalid) {
          firstInvalid.scrollIntoView({ behavior: "smooth", block: "center" });
          firstInvalid.focus();
        }
      }

      this.classList.add("was-validated");
    });

    // Remove invalid styling when user starts typing
    const inputs = form.querySelectorAll("input, select, textarea");
    inputs.forEach((input) => {
      input.addEventListener("input", function () {
        if (this.classList.contains("is-invalid")) {
          this.classList.remove("is-invalid");
          const errorMsg = this.nextElementSibling;
          if (errorMsg && errorMsg.classList.contains("invalid-feedback")) {
            errorMsg.textContent = "";
          }
        }
      });
    });
  });
}

// Shift countdown timers
function initShiftTimers() {
  const shiftCards = document.querySelectorAll(".shift-card");

  shiftCards.forEach((card) => {
    const dateElement = card.querySelector(".shift-date");
    const timeElement = card.querySelector(".shift-time");

    if (dateElement && timeElement) {
      const dateText = dateElement.textContent;
      const timeText = timeElement.textContent;

      // Parse date and time (adjust based on your actual format)
      const shiftDate = new Date(dateText + " " + timeText.split(" - ")[0]);
      const now = new Date();

      const timeDiff = shiftDate - now;

      if (timeDiff > 0) {
        const hoursUntil = Math.floor(timeDiff / (1000 * 60 * 60));

        // Add countdown badge
        const countdownBadge = document.createElement("span");
        countdownBadge.className = "countdown-badge";

        if (hoursUntil < 24) {
          countdownBadge.className += " badge-danger";
          countdownBadge.textContent = `Starts in ${hoursUntil}h`;
        } else if (hoursUntil < 48) {
          countdownBadge.className += " badge-warning";
          countdownBadge.textContent = `Starts tomorrow`;
        } else {
          countdownBadge.className += " badge-success";
          const daysUntil = Math.floor(hoursUntil / 24);
          countdownBadge.textContent = `${daysUntil}d until shift`;
        }

        card.querySelector(".shift-header").appendChild(countdownBadge);
      }
    }
  });
}

// Responsive menu for mobile
function initResponsiveMenu() {
  const navbar = document.querySelector(".navbar");
  if (!navbar) return;

  // Create mobile menu button
  const menuButton = document.createElement("button");
  menuButton.className = "mobile-menu-button";
  menuButton.innerHTML = '<i class="fas fa-bars"></i>';
  menuButton.style.display = "none";

  const navLinks = document.querySelector(".nav-links");
  if (navLinks) {
    navbar.querySelector(".container").appendChild(menuButton);

    menuButton.addEventListener("click", function () {
      navLinks.classList.toggle("show");
    });

    // Check window size
    function checkWindowSize() {
      if (window.innerWidth <= 768) {
        menuButton.style.display = "block";
        navLinks.classList.add("mobile-links");
        if (!navLinks.classList.contains("show")) {
          navLinks.style.display = "none";
        }
      } else {
        menuButton.style.display = "none";
        navLinks.classList.remove("mobile-links", "show");
        navLinks.style.display = "";
      }
    }

    checkWindowSize();
    window.addEventListener("resize", checkWindowSize);
  }
}

// Auto-refresh shift data every 30 seconds
function autoRefreshShifts() {
  const shiftSection = document.querySelector(".shifts-grid");
  if (shiftSection && window.location.pathname === "/") {
    setInterval(() => {
      fetch("/api/shifts")
        .then((response) => response.json())
        .then((data) => {
          // Update shift cards with new data
          console.log("Refreshed shift data:", data);
          // You would implement DOM updating here based on the data
        })
        .catch((error) => console.error("Error refreshing shifts:", error));
    }, 30000); // 30 seconds
  }
}

// Initialize auto-refresh
setTimeout(autoRefreshShifts, 5000);

// Export to CSV functionality
function exportToCSV(data, filename) {
  const csvRows = [];

  // Get headers
  const headers = Object.keys(data[0]);
  csvRows.push(headers.join(","));

  // Get rows
  for (const row of data) {
    const values = headers.map((header) => {
      const escaped = ("" + row[header]).replace(/"/g, '\\"');
      return `"${escaped}"`;
    });
    csvRows.push(values.join(","));
  }

  // Download
  const blob = new Blob([csvRows.join("\n")], { type: "text/csv" });
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.setAttribute("hidden", "");
  a.setAttribute("href", url);
  a.setAttribute("download", filename);
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
}

// Add confirmation for destructive actions
function confirmAction(message) {
  return confirm(message || "Are you sure you want to proceed?");
}

// Format currency
function formatCurrency(amount) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 2,
  }).format(amount);
}

// Format date
function formatDate(dateString) {
  const date = new Date(dateString);
  return date.toLocaleDateString("en-US", {
    weekday: "short",
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

// Format time
function formatTime(timeString) {
  const time = new Date("2000-01-01T" + timeString);
  return time.toLocaleTimeString("en-US", {
    hour: "numeric",
    minute: "2-digit",
    hour12: true,
  });
}

// Calculate shift duration
function calculateDuration(startTime, endTime) {
  const start = new Date("2000-01-01T" + startTime);
  const end = new Date("2000-01-01T" + endTime);
  const diffMs = end - start;
  const diffHrs = Math.floor(diffMs / (1000 * 60 * 60));
  const diffMins = Math.floor((diffMs % (1000 * 60 * 60)) / (1000 * 60));

  if (diffMins === 0) {
    return `${diffHrs} hours`;
  }
  return `${diffHrs}h ${diffMins}m`;
}

// Export functions to global scope
window.BakerySystem = {
  exportToCSV,
  confirmAction,
  formatCurrency,
  formatDate,
  formatTime,
  calculateDuration,
};
