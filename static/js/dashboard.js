// Dashboard JavaScript

let pnlChart = null;
let updateInterval = null;

$(document).ready(function() {
    console.log('Dashboard loaded');
    
    // Initialize chart
    initChart();
    
    // Button handlers
    $('#start-btn').click(startEngine);
    $('#stop-btn').click(stopEngine);
    $('#analyze-btn').click(analyzeNow);
    $('#export-btn').click(exportData);
    
    // Initial update
    updateDashboard();
    
    // Update dashboard every 5 seconds
    updateInterval = setInterval(updateDashboard, 5000);
    
    // Check engine status every 2 seconds
    setInterval(updateEngineStatus, 2000);
});

function updateDashboard() {
    console.log('Updating dashboard...');
    
    // Get portfolio stats
    $.get('/api/portfolio', function(data) {
        updatePortfolioStats(data);
    }).fail(function(error) {
        console.error('Error fetching portfolio:', error);
    });
    
    // Get positions
    $.get('/api/positions', function(data) {
        updatePositionsTable(data);
    }).fail(function(error) {
        console.error('Error fetching positions:', error);
    });
    
    // Get signals
    $.get('/api/signals', function(data) {
        updateSignalsTable(data);
    }).fail(function(error) {
        console.error('Error fetching signals:', error);
    });
    
    // Get performance
    $.get('/api/performance', function(data) {
        updatePerformanceMetrics(data);
    }).fail(function(error) {
        console.error('Error fetching performance:', error);
    });
    
    // Get trades
    $.get('/api/trades', function(data) {
        updateTradesTable(data);
    }).fail(function(error) {
        console.error('Error fetching trades:', error);
    });
}

function updatePortfolioStats(data) {
    const format = (val) => val ? '$' + val.toFixed(2) : '$0';
    
    $('#current-capital').text(format(data.current_capital));
    $('#portfolio-value').text(format(data.total_portfolio_value));
    $('#total-pnl').text(format(data.total_pnl)).removeClass('negative');
    $('#daily-pnl').text(format(data.daily_pnl)).removeClass('negative');
    $('#return-percent').text((data.total_return_percent || 0).toFixed(2) + '%');
    $('#win-rate').text((data.win_rate || 0).toFixed(1) + '%');
    
    // Color code P&L
    if (data.total_pnl < 0) {
        $('#total-pnl').addClass('negative');
    }
    if (data.daily_pnl < 0) {
        $('#daily-pnl').addClass('negative');
    }
}

function updatePositionsTable(data) {
    const tbody = $('#positions-table-body');
    
    if (!data || data.length === 0) {
        tbody.html('<tr><td colspan="6" style="text-align: center; color: #999;">No open positions</td></tr>');
        return;
    }
    
    let html = '';
    data.forEach(pos => {
        const unrealizedPnL = pos.unrealized_pnl || 0;
        const unrealizedPnLPercent = pos.unrealized_pnl_percent || 0;
        const pnlClass = unrealizedPnL >= 0 ? 'positive' : 'negative';
        
        html += `
            <tr>
                <td>${pos.symbol}</td>
                <td>${pos.quantity}</td>
                <td>$${pos.entry_price.toFixed(2)}</td>
                <td>$${(pos.entry_price + (unrealizedPnL / pos.quantity)).toFixed(2)}</td>
                <td class="${pnlClass}">$${unrealizedPnL.toFixed(2)}</td>
                <td class="${pnlClass}">${unrealizedPnLPercent.toFixed(2)}%</td>
            </tr>
        `;
    });
    
    tbody.html(html);
}

function updateSignalsTable(data) {
    const tbody = $('#signals-table-body');
    
    if (!data || Object.keys(data).length === 0) {
        tbody.html('<tr><td colspan="5" style="text-align: center; color: #999;">No active signals</td></tr>');
        return;
    }
    
    let html = '';
    for (const [symbol, signal] of Object.entries(data)) {
        const signalClass = signal.signal === 'BUY' ? 'signal-buy' : 
                           signal.signal === 'SELL' ? 'signal-sell' : 'signal-hold';
        
        html += `
            <tr>
                <td><strong>${symbol}</strong></td>
                <td class="${signalClass}">${signal.signal}</td>
                <td>$${signal.entry_price ? signal.entry_price.toFixed(2) : 'N/A'}</td>
                <td>${(signal.confidence * 100).toFixed(1)}%</td>
                <td>${new Date(signal.time).toLocaleTimeString()}</td>
            </tr>
        `;
    }
    
    tbody.html(html);
}

function updateTradesTable(data) {
    const tbody = $('#trades-table-body');
    
    if (!data || data.length === 0) {
        tbody.html('<tr><td colspan="6" style="text-align: center; color: #999;">No closed trades</td></tr>');
        return;
    }
    
    let html = '';
    data.slice(0, 10).forEach(trade => {
        const pnlClass = trade.pnl >= 0 ? 'positive' : 'negative';
        
        html += `
            <tr>
                <td>${trade.symbol}</td>
                <td>$${trade.entry_price.toFixed(2)}</td>
                <td>$${(trade.exit_price || 'N/A').toFixed(2)}</td>
                <td>${trade.quantity}</td>
                <td class="${pnlClass}">$${(trade.pnl || 0).toFixed(2)}</td>
                <td class="${pnlClass}">${(trade.pnl_percent || 0).toFixed(2)}%</td>
            </tr>
        `;
    });
    
    tbody.html(html);
}

function updatePerformanceMetrics(data) {
    $('#total-trades').text(data.total_trades || 0);
    $('#winning-trades').text(data.winning_trades || 0);
    $('#losing-trades').text(data.losing_trades || 0);
    $('#profit-factor').text((data.profit_factor || 0).toFixed(2));
    $('#avg-profit').text('$' + (data.avg_profit || 0).toFixed(2));
    $('#avg-loss').text('$' + (data.avg_loss || 0).toFixed(2));
}

function updateEngineStatus() {
    $.get('/api/engine/status', function(data) {
        const badge = $('#engine-status');
        if (data.running) {
            badge.text('RUNNING').removeClass('stopped').addClass('running');
        } else {
            badge.text('STOPPED').removeClass('running').addClass('stopped');
        }
    });
}

function startEngine() {
    $.post('/api/engine/start', function() {
        alert('Trading engine started!');
        updateEngineStatus();
        updateDashboard();
    }).fail(function(error) {
        alert('Error starting engine: ' + error.responseJSON.error);
    });
}

function stopEngine() {
    if (confirm('Are you sure you want to stop the trading engine?')) {
        $.post('/api/engine/stop', function() {
            alert('Trading engine stopped!');
            updateEngineStatus();
        }).fail(function(error) {
            alert('Error stopping engine: ' + error.responseJSON.error);
        });
    }
}

function analyzeNow() {
    $.post('/api/analyze', function() {
        alert('Analysis triggered!');
        setTimeout(updateDashboard, 1000);
    }).fail(function(error) {
        alert('Error analyzing: ' + error.responseJSON.error);
    });
}

function exportData() {
    $.get('/api/export', function() {
        alert('Data exported to trades_export.json');
    }).fail(function(error) {
        alert('Error exporting data: ' + error.responseJSON.error);
    });
}

function initChart() {
    const ctx = document.getElementById('pnl-chart');
    if (ctx) {
        pnlChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'P&L',
                    data: [],
                    borderColor: '#2563eb',
                    backgroundColor: 'rgba(37, 99, 235, 0.1)',
                    tension: 0.4,
                    fill: true,
                    pointBackgroundColor: '#2563eb',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: true,
                        labels: {
                            color: '#cbd5e1'
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            color: '#cbd5e1'
                        },
                        grid: {
                            color: '#334155'
                        }
                    },
                    x: {
                        ticks: {
                            color: '#cbd5e1'
                        },
                        grid: {
                            color: '#334155'
                        }
                    }
                }
            }
        });
    }
}
