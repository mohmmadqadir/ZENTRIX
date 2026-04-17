export const BASE_URL = "https://zentrix-a42k.onrender.com";

export const getUserId = () => {
  let userId = localStorage.getItem('zentrix_user_id');
  if (!userId) {
    userId = crypto.randomUUID();
    localStorage.setItem('zentrix_user_id', userId);
  }
  return userId;
};
