import React from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Star, TrendingUp, Shield, Users, ChefHat, BarChart3 } from 'lucide-react';

const LandingPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-100 via-dark-200 to-dark-300 text-white">
      {/* Navbar */}
      <nav className="container mx-auto px-6 py-4 flex justify-between items-center">
        <motion.div 
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="text-2xl font-bold flex items-center gap-2"
        >
          <Star className="text-primary-500 fill-primary-500" />
          RateResto
        </motion.div>
        <div className="flex gap-4">
          <Link to="/login" className="btn-secondary">Login</Link>
          <Link to="/register" className="btn-primary">Get Started</Link>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="container mx-auto px-6 py-20 text-center">
        <motion.h1 
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          className="text-5xl md:text-7xl font-bold mb-6"
        >
          Predict Restaurant Ratings with{" "}
          <span className="text-primary-500">AI Power</span>
        </motion.h1>
        <motion.p 
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.2 }}
          className="text-xl text-gray-300 mb-8 max-w-3xl mx-auto"
        >
          Advanced machine learning algorithms analyze customer reviews and business features 
          to predict restaurant ratings. Get actionable insights to improve your business.
        </motion.p>
        <motion.div 
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.4 }}
          className="flex gap-4 justify-center"
        >
          <Link to="/register" className="btn-primary text-lg px-8 py-3">
            Start Free Trial
          </Link>
          <a href="#features" className="btn-secondary text-lg px-8 py-3">
            Learn More
          </a>
        </motion.div>
      </section>

      {/* Features Section */}
      <section id="features" className="container mx-auto px-6 py-20">
        <h2 className="text-4xl font-bold text-center mb-12">Powerful Features</h2>
        <div className="grid md:grid-cols-3 gap-8">
          {[
            { icon: TrendingUp, title: "ML Predictions", desc: "Accurate rating predictions using advanced algorithms" },
            { icon: BarChart3, title: "Analytics Dashboard", desc: "Comprehensive business insights and trends" },
            { icon: Shield, title: "Sentiment Analysis", desc: "Understand customer feedback automatically" },
            { icon: Users, title: "Multi-Role Access", desc: "Separate panels for customers, owners, and admins" },
            { icon: ChefHat, title: "Smart Recommendations", desc: "AI-powered suggestions to improve ratings" },
            { icon: Star, title: "Review Management", desc: "Track and respond to customer reviews" },
          ].map((feature, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              className="card bg-dark-200/50 backdrop-blur-sm p-6 hover:bg-dark-200 transition-all"
            >
              <feature.icon className="w-12 h-12 text-primary-500 mb-4" />
              <h3 className="text-xl font-semibold mb-2">{feature.title}</h3>
              <p className="text-gray-400">{feature.desc}</p>
            </motion.div>
          ))}
        </div>
      </section>

      {/* CTA Section */}
      <section className="container mx-auto px-6 py-20 text-center">
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          whileInView={{ opacity: 1, scale: 1 }}
          className="card bg-gradient-to-r from-primary-600 to-primary-800 p-12"
        >
          <h2 className="text-3xl font-bold mb-4">Ready to Transform Your Restaurant Business?</h2>
          <p className="text-lg mb-6 opacity-90">Join hundreds of restaurant owners using our platform</p>
          <Link to="/register" className="btn-secondary text-lg px-8 py-3 inline-block">
            Get Started Now
          </Link>
        </motion.div>
      </section>

      {/* Footer */}
      <footer className="border-t border-gray-800 mt-20">
        <div className="container mx-auto px-6 py-8 text-center text-gray-400">
          <p>&copy; 2024 RateResto. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;
