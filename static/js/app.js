/**
 * Project Phoenix — Frontend App
 * Forms, tracking, animations, modal handling
 */

(function() {
  'use strict';

  // ═══════════════════════════════════════════════════════════════
  // CONFIG
  // ═══════════════════════════════════════════════════════════════

  const CONFIG = {
    apiBase: '',
    scrollOffset: 80,
    trackInterval: 5000
  };

  // ═══════════════════════════════════════════════════════════════
  // DOM READY
  // ═══════════════════════════════════════════════════════════════

  document.addEventListener('DOMContentLoaded', function() {
    initNavigation();
    initScrollAnimations();
    initOptinForm();
    initBookingForm();
    initContactForm();
    initAnalytics();
    initSmoothScroll();
  });

  // ═══════════════════════════════════════════════════════════════
  // NAVIGATION
  // ═══════════════════════════════════════════════════════════════

  function initNavigation() {
    const nav = document.querySelector('.nav');
    let lastScroll = 0;

    window.addEventListener('scroll', function() {
      const currentScroll = window.pageYOffset;
      if (currentScroll > 100) {
        nav.style.background = 'rgba(10,10,10,0.98)';
      } else {
        nav.style.background = 'rgba(10,10,10,0.95)';
      }
      lastScroll = currentScroll;
    });
  }

  // ═══════════════════════════════════════════════════════════════
  // SMOOTH SCROLL
  // ═══════════════════════════════════════════════════════════════

  function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
      anchor.addEventListener('click', function(e) {
        const targetId = this.getAttribute('href');
        if (targetId === '#') return;
        const target = document.querySelector(targetId);
        if (target) {
          e.preventDefault();
          const offset = target.getBoundingClientRect().top + window.pageYOffset - CONFIG.scrollOffset;
          window.scrollTo({ top: offset, behavior: 'smooth' });
        }
      });
    });
  }

  // ═══════════════════════════════════════════════════════════════
  // SCROLL ANIMATIONS
  // ═══════════════════════════════════════════════════════════════

  function initScrollAnimations() {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.15, rootMargin: '0px 0px -50px 0px' });

    document.querySelectorAll('.animate-on-scroll').forEach(el => {
      observer.observe(el);
    });
  }

  // ═══════════════════════════════════════════════════════════════
  // MODAL
  // ═══════════════════════════════════════════════════════════════

  window.openBookingModal = function(tier) {
    const modal = document.getElementById('booking-modal');
    const tierSelect = document.getElementById('booking-tier');
    if (tier && tierSelect) {
      tierSelect.value = tier;
    }
    modal.classList.add('active');
    document.body.style.overflow = 'hidden';
    trackEvent('modal_open', { tier: tier || 'discovery' });
  };

  window.closeBookingModal = function() {
    const modal = document.getElementById('booking-modal');
    modal.classList.remove('active');
    document.body.style.overflow = '';
  };

  // Close on overlay click
  document.getElementById('booking-modal')?.addEventListener('click', function(e) {
    if (e.target === this) closeBookingModal();
  });

  // Close on Escape
  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') closeBookingModal();
  });

  // ═══════════════════════════════════════════════════════════════
  // FORM HELPERS
  // ═══════════════════════════════════════════════════════════════

  function showMessage(containerId, text, isError) {
    const el = document.getElementById(containerId);
    if (!el) return;
    el.textContent = text;
    el.className = 'form-message ' + (isError ? 'error' : 'success');
    setTimeout(() => { el.className = 'form-message'; el.textContent = ''; }, 8000);
  }

  function setButtonLoading(btn, loading) {
    if (loading) {
      btn.dataset.originalText = btn.textContent;
      btn.textContent = 'Processing...';
      btn.disabled = true;
    } else {
      btn.textContent = btn.dataset.originalText || btn.textContent;
      btn.disabled = false;
    }
  }

  async function apiPost(endpoint, data) {
    const response = await fetch(CONFIG.apiBase + endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    return response.json();
  }

  // ═══════════════════════════════════════════════════════════════
  // OPT-IN FORM
  // ═══════════════════════════════════════════════════════════════

  function initOptinForm() {
    const form = document.getElementById('optin-form');
    if (!form) return;

    form.addEventListener('submit', async function(e) {
      e.preventDefault();
      const btn = form.querySelector('button[type="submit"]');
      setButtonLoading(btn, true);

      const data = {
        name: form.name.value.trim(),
        email: form.email.value.trim(),
        source: 'lead_magnet'
      };

      try {
        const result = await apiPost('/api/subscribe', data);
        if (result.success) {
          showMessage('optin-message', result.message || 'Welcome to Project Phoenix! Check your email.', false);
          form.reset();
          trackEvent('lead_capture', { source: 'lead_magnet' });
        } else {
          showMessage('optin-message', result.error || 'Something went wrong. Try again.', true);
        }
      } catch (err) {
        showMessage('optin-message', 'Network error. Please try again.', true);
      } finally {
        setButtonLoading(btn, false);
      }
    });
  }

  // ═══════════════════════════════════════════════════════════════
  // BOOKING FORM
  // ═══════════════════════════════════════════════════════════════

  function initBookingForm() {
    const form = document.getElementById('booking-form');
    if (!form) return;

    form.addEventListener('submit', async function(e) {
      e.preventDefault();
      const btn = form.querySelector('button[type="submit"]');
      setButtonLoading(btn, true);

      const data = {
        name: form.name.value.trim(),
        email: form.email.value.trim(),
        phone: form.phone.value.trim(),
        tier: form.tier.value,
        message: form.message.value.trim(),
        preferred_date: form.preferred_date.value
      };

      try {
        const result = await apiPost('/api/book', data);
        if (result.success) {
          showMessage('booking-message', 'Your call is booked! Check your email for confirmation.', false);
          form.reset();
          trackEvent('booking_created', { tier: data.tier });
          setTimeout(closeBookingModal, 3000);
        } else {
          showMessage('booking-message', result.error || 'Booking failed. Try again.', true);
        }
      } catch (err) {
        showMessage('booking-message', 'Network error. Please try again.', true);
      } finally {
        setButtonLoading(btn, false);
      }
    });
  }

  // ═══════════════════════════════════════════════════════════════
  // CONTACT FORM
  // ═══════════════════════════════════════════════════════════════

  function initContactForm() {
    const form = document.getElementById('contact-form');
    if (!form) return;

    form.addEventListener('submit', async function(e) {
      e.preventDefault();
      const btn = form.querySelector('button[type="submit"]');
      setButtonLoading(btn, true);

      const data = {
        name: form.name.value.trim(),
        email: form.email.value.trim(),
        subject: form.subject.value.trim(),
        message: form.message.value.trim()
      };

      try {
        const result = await apiPost('/api/contact', data);
        if (result.success) {
          showMessage('contact-message', 'Message sent! I\'ll get back to you within 24 hours.', false);
          form.reset();
          trackEvent('contact_form', {});
        } else {
          showMessage('contact-message', result.error || 'Failed to send. Try again.', true);
        }
      } catch (err) {
        showMessage('contact-message', 'Network error. Please try again.', true);
      } finally {
        setButtonLoading(btn, false);
      }
    });
  }

  // ═══════════════════════════════════════════════════════════════
  // ANALYTICS / TRACKING
  // ═══════════════════════════════════════════════════════════════

  let sessionStartTime = Date.now();
  let pageTime = 0;
  let scrollDepth = 0;

  function initAnalytics() {
    // Track page view
    trackEvent('page_view', {
      page: window.location.pathname,
      referrer: document.referrer
    });

    // Track scroll depth
    window.addEventListener('scroll', throttle(function() {
      const docHeight = document.documentElement.scrollHeight - window.innerHeight;
      const currentDepth = Math.round((window.scrollY / docHeight) * 100);
      if (currentDepth > scrollDepth) {
        scrollDepth = currentDepth;
        if (scrollDepth % 25 === 0) {
          trackEvent('scroll_depth', { depth: scrollDepth });
        }
      }
    }, 500));

    // Track time on page
    setInterval(function() {
      pageTime += CONFIG.trackInterval / 1000;
      if (pageTime % 30 === 0) {
        trackEvent('time_on_page', { seconds: pageTime });
      }
    }, CONFIG.trackInterval);

    // Track CTA clicks
    document.querySelectorAll('.btn-primary, .btn-secondary, .nav-cta').forEach(btn => {
      btn.addEventListener('click', function() {
        const text = this.textContent.trim();
        const section = this.closest('section')?.id || 'unknown';
        trackEvent('cta_click', { text: text, section: section });
      });
    });

    // Track offer card hovers
    document.querySelectorAll('.offer-card').forEach(card => {
      card.addEventListener('mouseenter', function() {
        const tier = this.querySelector('.offer-tier')?.textContent?.trim();
        trackEvent('offer_hover', { tier: tier });
      });
    });
  }

  function trackEvent(eventName, data) {
    const payload = {
      page: window.location.pathname,
      referrer: document.referrer,
      time_on_page: Math.round((Date.now() - sessionStartTime) / 1000),
      ...data
    };

    // Send to backend
    fetch(CONFIG.apiBase + '/api/analytics/track', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      keepalive: true
    }).catch(() => {});

    // Also log to console in dev
    if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
      console.log('[Track]', eventName, payload);
    }
  }

  // ═══════════════════════════════════════════════════════════════
  // UTILITIES
  // ═══════════════════════════════════════════════════════════════

  function throttle(func, limit) {
    let inThrottle;
    return function() {
      const args = arguments;
      const context = this;
      if (!inThrottle) {
        func.apply(context, args);
        inThrottle = true;
        setTimeout(() => inThrottle = false, limit);
      }
    };
  }

})();
